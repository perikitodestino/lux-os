import json
from contextlib import contextmanager
from .streaming import receive
import re
import sqlite3
import sys
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

from modules.paths import CONVERSATION, MEMORY, PROFILE, SECRETS


APP = Path(__file__).resolve().parent
RECENT = 8
STOP = set("para esto esta que cual como sobre pero puedes acuerdas recuerdas tema del las los una uno por hace he elegi decidido donde mis sus esta con".split())
ALIASES = {"ojitos": "ultrasonidos", "ultrasonido": "ultrasonidos", "pantallita": "lcd",
           "pantalla": "lcd", "soportes": "soporte", "rueda": "ruedas"}


def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.casefold())
                   if unicodedata.category(c) != "Mn")


def words(text):
    return {ALIASES.get(word, word) for word in re.findall(r"[a-z0-9]{3,30}", normalize(text)) if word not in STOP}


def topic_key(topic):
    tokens = re.findall(r"[a-z0-9]+", normalize(topic))
    return " ".join(ALIASES.get(token, token) for token in tokens if token not in {"el", "la", "los", "las"})


def match_context(text):
    candidates = words(text)
    tokens = list(dict.fromkeys(t for t in (ALIASES.get(w, w) for w in
        reversed(re.findall(r"[a-z0-9]{3,30}", normalize(text)))) if t in candidates))[:12]
    return " OR ".join(f'"{token}"' for token in tokens)


class Memory:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            PRAGMA journal_mode = WAL;
            CREATE TABLE IF NOT EXISTS memory_use (turn INTEGER, origin INTEGER, PRIMARY KEY(turn,origin));
            CREATE TABLE IF NOT EXISTS delivery (
                turn INTEGER PRIMARY KEY, status TEXT NOT NULL, replay_of INTEGER, fragments INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS threads (id INTEGER PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS turns (
                id INTEGER PRIMARY KEY, thread INTEGER, said TEXT, answer TEXT,
                usable INTEGER DEFAULT 1, created TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS memory (
                key TEXT PRIMARY KEY, topic TEXT, value TEXT, origin INTEGER,
                updated TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS memory_actions (
                operation TEXT, topic TEXT, origin INTEGER, at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE VIRTUAL TABLE IF NOT EXISTS search_turns USING fts5(
                content, tokenize = 'unicode61 remove_diacritics 2'
            );
            INSERT INTO threads (id) SELECT 1 WHERE NOT EXISTS (SELECT 1 FROM threads);
        """)
        self.db.commit()
        self.thread = self.db.execute("SELECT max(id) FROM threads").fetchone()[0]

    def delivered(self, turn, status, fragments=0, previous=None):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO delivery VALUES(?,?,?,?)",
                            (turn, status, previous, fragments))
            if status == "played":
                self.db.execute("UPDATE turns SET usable=1 WHERE id=?", (turn,))
                self.complete(turn, self.db.execute("SELECT answer FROM turns WHERE id=?", (turn,)).fetchone()[0])

    def new(self):
        with self.db:
            self.thread = self.db.execute("INSERT INTO threads DEFAULT VALUES").lastrowid

    def begin(self, phrase, usable=True):
        with self.db:
            return self.db.execute("INSERT INTO turns(thread, said, usable) VALUES (?,?,?)",
                                   (self.thread, phrase, int(usable))).lastrowid

    def complete(self, turn, answer):
        with self.db:
            row = self.db.execute("SELECT said, usable FROM turns WHERE id=?", (turn,)).fetchone()
            self.db.execute("UPDATE turns SET answer=? WHERE id=?", (answer, turn))
            if row["usable"]:
                self.db.execute("INSERT INTO search_turns(rowid, content) VALUES (?,?)",
                                (turn, " ".join(sorted(words(row["said"] + " " + answer)))))

    def pending(self):
        return self.db.execute(
            "SELECT id, said FROM turns WHERE thread=? AND answer IS NULL AND usable=1 ORDER BY id DESC LIMIT 1",
            (self.thread,)).fetchone()

    def recent(self):
        return list(reversed(self.db.execute(
            "SELECT id, said, answer FROM turns WHERE thread=? AND answer IS NOT NULL AND usable=1 ORDER BY id DESC LIMIT ?",
            (self.thread, RECENT)).fetchall()))

    def exact(self, topic):
        key = topic_key(topic)
        if key:
            return self.db.execute("SELECT * FROM memory WHERE key=?", (key,)).fetchone()

    def find(self, query):
        key = topic_key(query)
        records = self.db.execute("SELECT * FROM memory ORDER BY updated DESC").fetchall()
        exact = [r for r in records if r["key"] == key]
        if exact:
            return exact
        terms = words(query)
        ranked = [(len(terms & words(r["topic"] + " " + r["value"])), r) for r in records]
        return [r for score, r in sorted(ranked, key=lambda it: -it[0]) if score > 0]

    def exclude(self, record):
        value = normalize(record["value"])
        key_words = words(record["topic"])
        literal = re.compile(r"(?<!\w)" + re.escape(value) + r"(?!\w)")
        # Legacy facts have no provenance. Restrict orphan matches to direct assertions.
        assertion = re.compile(r"\b(?:vives en|te llamas|prefieres|te gusta|tu [^.!?]{1,60} es)\s+" +
                               re.escape(value) + r"(?!\w)")
        excluded = []
        for row in self.db.execute("SELECT id, said, answer FROM turns WHERE usable=1"):
            body = normalize(row["said"] + " " + (row["answer"] or ""))
            linked = self.db.execute("SELECT 1 FROM memory_use WHERE turn=? AND origin=?",
                                     (row["id"], record["origin"])).fetchone()
            if (row["id"] == record["origin"] or (linked and literal.search(body)) or
                    assertion.search(body) or (literal.search(body) and key_words <= words(body))):
                excluded.append((row["id"],))
        self.db.executemany("UPDATE turns SET usable=0 WHERE id=?", excluded)
        self.db.executemany("DELETE FROM search_turns WHERE rowid=?", excluded)

    def remember(self, topic, value, origin, operation="guardar"):
        key = topic_key(topic)
        with self.db:
            previous = self.db.execute("SELECT * FROM memory WHERE key=?", (key,)).fetchone()
            if previous and normalize(previous["value"]) != normalize(value):
                self.exclude(previous)
            self.db.execute("""
                INSERT INTO memory(key,topic,value,origin) VALUES (?,?,?,?)
                ON CONFLICT(key) DO UPDATE SET topic=excluded.topic,value=excluded.value,
                    origin=excluded.origin,updated=CURRENT_TIMESTAMP
            """, (key, topic, value, origin))
            self.db.execute("INSERT INTO memory_actions(operation,topic,origin) VALUES (?,?,?)",
                            (operation, topic, origin))

    def forget(self, record, origin):
        with self.db:
            self.exclude(record)
            self.db.execute("DELETE FROM memory WHERE key=?", (record["key"],))
            self.db.execute("INSERT INTO memory_actions(operation,topic,origin) VALUES ('olvidar',?,?)",
                            (record["topic"], origin))

    def context(self, query):
        recent = self.recent()
        first = recent[0]["id"] if recent else 0
        search = match_context(query)
        related = []
        if search:
            related = self.db.execute("""
                SELECT t.id, t.said, t.answer FROM search_turns JOIN turns t ON t.id=search_turns.rowid
                WHERE search_turns MATCH ? AND t.usable=1 AND (t.thread != ? OR t.id < ?)
                ORDER BY bm25(search_turns) LIMIT 3
            """, (search, self.thread, first)).fetchall()
        old = self.db.execute("""
            SELECT id, said, answer FROM turns WHERE thread=? AND id<? AND usable=1 AND answer IS NOT NULL
            ORDER BY id DESC LIMIT 6
        """, (self.thread, first)).fetchall()
        old = [row for row in old if row["id"] not in {hit["id"] for hit in related}]
        facts = self.find(query)[:5]
        self.used = [r["origin"] for r in facts]
        memory_note = "\n".join(f"- {r['topic']}: {r['value']}" for r in facts)
        evidence = "\n".join(f"- Usuario: {r['said'][:190]} / Lux: {r['answer'][:190]}" for r in related)
        summary = "\n".join(f"- Usuario: {r['said'][:150]} / Lux: {r['answer'][:150]}" for r in reversed(old))
        messages = [{"role": role, "content": row[field]} for row in recent
                    for role, field in (("user", "said"), ("assistant", "answer"))]
        return memory_note, evidence, summary, messages


def request_answer(key, model, instructions, messages, speech=None):
    for token_limit in (720, 1200):
        req = urllib.request.Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps({
                "model": model, "instructions": instructions, "input": messages,
                "reasoning": {"effort": "none"}, "max_output_tokens": token_limit, "store": False, "stream": speech is not None,
            }).encode(), headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as reply:
                result = receive(reply, speech) if speech is not None else json.load(reply)
        except urllib.error.HTTPError as error:
            raise RuntimeError(f"OpenAI devolvió HTTP {error.code}") from None
        if result.get("status") == "completed":
            break
        if result.get("status") != "incomplete":
            raise RuntimeError("Respuesta sin completar")
        if speech is not None and speech.started:
            raise RuntimeError("Respuesta interrumpida tras comenzar la voz")
        if speech is not None:
            speech.buffer = ""
        reason = (result.get("incomplete_details") or {}).get("reason")
        if reason != "max_output_tokens":
            raise RuntimeError(f"OpenAI devolvió una respuesta incompleta ({reason})")
    else:
        raise RuntimeError("La respuesta superó el límite de longitud de OpenAI")
    parts = []
    for item in result.get("output", []):
        if item.get("type") == "message":
            for part in item.get("content", []):
                if part.get("type") in {"output_text", "refusal"}:
                    parts.append((part.get("text") or part.get("refusal") or "").strip())
    answer = " ".join(parts).strip()
    if not answer:
        raise RuntimeError(f"La respuesta de OpenAI no contenía texto ({result.get('status')}).")
    return answer


class Dialogue:
    def __init__(self, data=MEMORY, config=None, simulated=None):
        data.mkdir(parents=True, exist_ok=True)
        self.config = config if config is not None else SECRETS
        self.model_file = (config if config is not None else CONVERSATION) / "model"
        self.real = Memory(data / "dialogo.sqlite3")
        self.demo = Memory(data / "dialogo-pruebas.sqlite3")
        self.simulated = simulated
        self.retry_id = self.retry_fish = self.output = None
        self.playing = False
        self.storage = self.demo if simulated is not None else self.real
        last = self.storage.db.execute("""
            SELECT t.id FROM turns t JOIN delivery d ON t.id=d.turn
            WHERE t.id=(SELECT max(id) FROM turns) AND t.thread=?
            AND d.status IN ('generated','failed','partial') AND t.answer IS NOT NULL
        """, (self.storage.thread,)).fetchone()
        if last:
            self.retry_id = last[0]
        self.identity = (APP / "identity.txt").read_text(encoding="utf-8").strip()
        self.hardware = (APP / "hardware.txt").read_text(encoding="utf-8").strip()
        try:
            self.profile = (config / "profile.txt" if config is not None else PROFILE).read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            self.profile = ""
        self.fish = None
        self.answers_in_fish = []

    @contextmanager
    def delivery(self, speech=None):
        self.playing = True
        self.output = None
        try:
            yield
        finally:
            self.playing = False
            if self.output is not None:
                failed = sys.exc_info()[0] is not None or (speech and (
                    speech.stop.is_set() or getattr(speech, "diverged", False)))
                count = speech.written if speech else 0
                state = ("partial" if count else "failed") if failed else "played"
                self.storage.delivered(self.output, state, count)
                self.retry_id = self.output if failed else None

    def reply(self, phrase, speech=None):
        phrase = phrase.strip()
        command = normalize(phrase).strip(" .¿?¡!,")
        command = re.sub(r"^lux[,\s]+", "", command)
        key_path = self.config / "openai.key"
        key = key_path.read_text(encoding="utf-8").strip() if key_path.is_file() else ""
        memory = self.storage
        retry = command in {"reintenta", "reintentalo", "intentalo otra vez"}
        if not retry:
            self.retry_id = self.retry_fish = None

        if command in {"activa el modo pez", "modo pez", "activa modo pez"}:
            self.fish = True
            self.answers_in_fish.clear()
            return "Modo pez activado."
        if command in {"desactiva el modo pez", "sal del modo pez", "desactiva modo pez"}:
            self.fish = None
            self.answers_in_fish.clear()
            return "He vuelto a la conversación normal."
        if command in {"nueva conversacion", "empieza una nueva conversacion"}:
            if self.fish:
                self.answers_in_fish.clear()
            else:
                memory.new()
            return "Empezamos una conversación nueva."

        turn = None
        if not self.fish:
            explicit = re.sub(r"^lux[,\s]+", "", phrase, flags=re.I).strip()
            save = re.fullmatch(r"recuerda(?: que)?\s+(.+?)\s*(?:\s+es\s+|:\s*|=\s*)(.+?)[.?!]*", explicit, flags=re.I)
            correct = re.fullmatch(r"(?:corrige|cambia)\s+(.+?)\s+a\s+(.+?)[.?!]*", explicit, flags=re.I)
            choice = re.fullmatch(r"(?:al final[,\s]+)?he elegido\s+(?:los |el |las |la )?(soportes?)\s+(.+?)[.?!]*",
                                  explicit, flags=re.I)
            recall = re.fullmatch(r"¿?qu[eé] recuerdas(?: de| sobre)?\s*(.*?)\??", explicit, flags=re.I)
            forget = re.fullmatch(r"olvida\s+(.+?)[.?!]*", explicit, flags=re.I)
            if correct and normalize(correct[1].strip()) in {"de tema", "el tema", "de asunto"}:
                correct = None
            if save or correct or choice:
                topic, value = (save or correct or choice).groups()
                topic, value = topic.strip(), value.strip()
                if correct and memory.exact(topic) is None:
                    return "¿Qué recuerdo quieres corregir? Dime el tema exacto."
                if (not topic_key(topic) or not value.strip(" .,!?") or len(value.split()) > 60
                        or re.search(r"\b(espera|mejor no|olvidalo|rectifico|me retracto|perdon)\b|,\s*no$", normalize(value))):
                    return "¿Qué dato quieres guardar y con qué valor?"
                turn = memory.begin(phrase, usable=False)
                memory.remember(topic, value, turn, "corregir" if correct else "guardar")
                answer = f"He guardado que {topic} es {value}."
                memory.complete(turn, answer)
                return answer
            if recall:
                query = recall.group(1).strip("¿? ")
                found = memory.find(query) if query else memory.db.execute("SELECT * FROM memory ORDER BY updated DESC").fetchall()
                return "Recuerdo " + "; ".join(f"{r['topic']}: {r['value']}" for r in found[:5]) if found else "Aún no tengo un recuerdo guardado sobre eso."
            if forget:
                exact = memory.exact(forget.group(1))
                if exact is None:
                    return "Dime el nombre del recuerdo que quieres que olvide."
                turn = memory.begin(phrase, usable=False)
                memory.forget(exact, turn)
                memory.complete(turn, "He retirado ese recuerdo.")
                return "He retirado ese recuerdo."
            if command.startswith(("recuerda ", "corrige ")):
                return "¿Qué dato quieres guardar y con qué valor?"
            if retry:
                pending = memory.db.execute("SELECT * FROM turns WHERE id=? AND thread=?",
                                            (self.retry_id, memory.thread)).fetchone()
                if pending is None:
                    return "No tengo ninguna respuesta pendiente."
                turn, phrase = pending["id"], pending["said"]
                if pending["answer"] is not None:
                    self.output = turn
                    return pending["answer"]
            else:
                turn = memory.begin(phrase)
            self.retry_id = turn

        if self.fish:
            if retry:
                if not self.retry_fish:
                    return "No tengo ninguna respuesta pendiente."
                phrase = self.retry_fish
            self.retry_fish = phrase
            facts, evidence, summary, history = "", "", "", self.answers_in_fish[-16:]
        else:
            facts, evidence, summary, history = memory.context(phrase)
        sections = [self.identity, "Estado del dispositivo:\n" + self.hardware]
        if self.profile and not self.fish:
            sections.append("Perfil de tu compañero\n" + self.profile)
        sections.extend([
            "Recuerdos confirmados:\n" + facts, "Fragmentos históricos:\n" + evidence,
            "Resumen extractivo del hilo:\n" + summary,
        ])
        instructions = "\n\n".join(sections)
        # Keep complete pairs. Never trim the current intervention or the identity.
        history = list(history)
        while history and sum(len(m["content"]) for m in history) > 24000:
            del history[:2]
        messages = history + [{"role": "user", "content": phrase}]
        if key and self.simulated is None:
            model_file = self.model_file
            model = model_file.read_text(encoding="utf-8").strip() if model_file.exists() else "gpt-6-luna"
            answer = request_answer(key, model, instructions, messages, speech)
        elif self.simulated:
            answer = self.simulated(instructions, messages)
        else:
            raise RuntimeError("Falta la credencial de conversación")
        if self.fish:
            self.retry_fish = None
            self.answers_in_fish = (messages + [{"role": "assistant", "content": answer}])[-16:]
        else:
            with memory.db:
                memory.db.executemany("INSERT OR IGNORE INTO memory_use VALUES(?,?)",
                                      [(turn, origin) for origin in memory.used])
                if self.playing:
                    memory.db.execute("UPDATE turns SET usable=0,answer=? WHERE id=?", (answer, turn))
                    memory.delivered(turn, "generated")
                    self.output = turn
                else:
                    memory.complete(turn, answer)
                    self.retry_id = None
        return answer
