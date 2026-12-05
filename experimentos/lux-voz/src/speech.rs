use std::io::Write;
use std::os::windows::process::CommandExt;
use std::path::PathBuf;
use std::process::{Command, Stdio};

const CREATE_NO_WINDOW: u32 = 0x0800_0000;
const REMOTE: &str = "destino@lux.local";

// SSH receives the message over stdin. Only this fixed string goes to the remote shell.
const SPEAK_COMMAND: &str = r#"text=$(cat) && LUX_TTS_VOICE=es_ES-sharvard-medium exec "$HOME/.local/bin/lux-dice" "$text""#;

pub fn speak(text: &str) -> Result<(), String> {
    let profile =
        std::env::var_os("USERPROFILE").ok_or("Windows no indicó el perfil de usuario.")?;
    let key = PathBuf::from(profile).join(".ssh").join("pi5_ed25519");
    if !key.is_file() {
        return Err(format!(
            "No encuentro la clave SSH de Lux en {}.",
            key.display()
        ));
    }

    let mut child = Command::new("ssh.exe")
        .args([
            "-T",
            "-o",
            "BatchMode=yes",
            "-o",
            "IdentitiesOnly=yes",
            "-o",
            "StrictHostKeyChecking=yes",
            "-o",
            "ConnectTimeout=5",
            "-o",
            "ServerAliveInterval=10",
            "-o",
            "ServerAliveCountMax=2",
            "-i",
        ])
        .arg(&key)
        .arg(REMOTE)
        .arg(SPEAK_COMMAND)
        .creation_flags(CREATE_NO_WINDOW)
        .stdin(Stdio::piped())
        .stdout(Stdio::null())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|error| format!("No se pudo abrir OpenSSH: {error}"))?;

    let write = child
        .stdin
        .take()
        .ok_or_else(|| "No se pudo abrir la entrada de SSH.".to_owned())
        .and_then(|mut stdin| {
            stdin
                .write_all(text.as_bytes())
                .map_err(|error| format!("No se pudo enviar el texto: {error}"))
        });
    let output = child
        .wait_with_output()
        .map_err(|error| format!("Se perdió la respuesta de Lux: {error}"))?;
    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr);
        let reason = stderr.trim();
        return if reason.is_empty() {
            Err(format!(
                "Lux no pudo reproducir el texto ({}).",
                output.status
            ))
        } else {
            Err(format!("Lux devolvió un error.\n{reason}"))
        };
    }

    write
}
