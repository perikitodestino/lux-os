import json
from .streaming import receive
import re
import sqlite3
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
    tokens = sorted(words(text))[:12]
    return " OR ".join(f'"{token}"' for token in tokens)


class Memory:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            PRAGMA journal_mode = WAL;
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
        excluded = []
        for row in self.db.execute("SELECT id, said, answer FROM turns WHERE usable=1"):
            body = normalize(row["said"] + " " + (row["answer"] or ""))
            if row["id"] == record["origin"] or (value in body and key_words <= words(body)):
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
                SELECT t.said, t.answer FROM search_turns JOIN turns t ON t.id=search_turns.rowid
                WHERE search_turns MATCH ? AND t.usable=1 AND (t.thread != ? OR t.id < ?)
                ORDER BY bm25(search_turns) LIMIT 3
            """, (search, self.thread, first)).fetchall()
        old = self.db.execute("""
            SELECT said, answer FROM turns WHERE thread=? AND id<? AND usable=1 AND answer IS NOT NULL
            ORDER BY id DESC LIMIT 6
        """, (self.thread, first)).fetchall()
        facts = self.find(query)[:5]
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
            with urllib.request.urlopen(req, timeout=30) as reply:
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
        self.identity = (APP / "identity.txt").read_text(encoding="utf-8").strip()
        self.hardware = (APP / "hardware.txt").read_text(encoding="utf-8").strip()
        try:
            self.profile = (config / "profile.txt" if config is not None else PROFILE).read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            self.profile = ""
        self.fish = None
        self.answers_in_fish = []

    def reply(self, phrase, speech=None):
        phrase = phrase.strip()
        command = normalize(phrase).strip(" .¿?¡!,")
        command = re.sub(r"^lux[,\s]+", "", command)
        key_path = self.config / "openai.key"
        key = key_path.read_text(encoding="utf-8").strip() if key_path.is_file() else ""
        memory = self.real if key else self.demo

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

        retry = command in {"reintenta", "reintentalo", "intentalo otra vez"}
        turn = None
        if not self.fish:
            explicit = re.sub(r"^lux[,\s]+", "", phrase, flags=re.I).strip()
            save = re.fullmatch(r"recuerda(?: que)?\s+(.+?)\s*(?:\s+es\s+|:\s*|=\s*)(.+?)[.?!]*", explicit, flags=re.I)
            correct = re.fullmatch(r"(?:corrige|cambia)\s+(.+?)\s+a\s+(.+?)[.?!]*", explicit, flags=re.I)
            choice = re.fullmatch(r"(?:al final[,\s]+)?he elegido\s+(?:los |el |las |la )?(soportes?)\s+(.+?)[.?!]*",
                                  explicit, flags=re.I)
            recall = re.fullmatch(r"¿?qu[eé] recuerdas(?: de| sobre)?\s*(.*?)\??", explicit, flags=re.I)
            forget = re.fullmatch(r"olvida\s+(.+?)[.?!]*", explicit, flags=re.I)
            if save or correct or choice:
                topic, value = (save or correct or choice).groups()
                topic, value = topic.strip(), value.strip()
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
                found = memory.find(forget.group(1))
                if not found:
                    return "Dime el nombre del recuerdo que quieres que olvide."
                if len(found) > 1:
                    return "¿Cuál quieres que olvide? " + ", ".join(r["topic"] for r in found[:5]) + "."
                turn = memory.begin(phrase, usable=False)
                memory.forget(found[0], turn)
                memory.complete(turn, "He retirado ese recuerdo.")
                return "He retirado ese recuerdo."
            if command.startswith(("recuerda ", "corrige ")):
                return "¿Qué dato quieres guardar y con qué valor?"
            if retry:
                pending = memory.pending()
                if pending is None:
                    return "No tengo ninguna respuesta pendiente."
                turn, phrase = pending["id"], pending["said"]
            else:
                turn = memory.begin(phrase)

        if self.fish:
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
        messages = history + [{"role": "user", "content": phrase}]
        if key:
            model_file = self.model_file
            model = model_file.read_text(encoding="utf-8").strip() if model_file.exists() else "gpt-6-luna"
            answer = request_answer(key, model, instructions, messages, speech)
        elif self.simulated:
            answer = self.simulated(instructions, messages)
        else:
            answer = f"Prueba local. He entendido: {phrase}"
        if self.fish:
            self.answers_in_fish = (messages + [{"role": "assistant", "content": answer}])[-16:]
        else:
            memory.complete(turn, answer)
        return answer
