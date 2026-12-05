#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod speech;

use eframe::egui::{self, Color32, RichText};
use std::sync::mpsc::{self, Receiver, TryRecvError};
use std::thread;

const ACCENT: Color32 = Color32::from_rgb(116, 229, 187);
const MUTED: Color32 = Color32::from_rgb(161, 179, 179);

fn main() -> eframe::Result {
    let options = eframe::NativeOptions {
        viewport: egui::ViewportBuilder::default()
            .with_inner_size([570.0, 380.0])
            .with_min_inner_size([450.0, 330.0]),
        ..Default::default()
    };

    eframe::run_native(
        "Lux Voz",
        options,
        Box::new(|cc| {
            cc.egui_ctx.set_theme(egui::Theme::Dark);
            let mut visuals = egui::Visuals::dark();
            visuals.panel_fill = Color32::from_rgb(20, 29, 34);
            visuals.extreme_bg_color = Color32::from_rgb(11, 18, 22);
            visuals.selection.bg_fill = Color32::from_rgb(41, 79, 70);
            cc.egui_ctx.set_visuals(visuals);
            Ok(Box::new(LuxApp::default()))
        }),
    )
}

#[derive(Default)]
struct LuxApp {
    text: String,
    status: Status,
}

#[derive(Default)]
enum Status {
    #[default]
    Ready,
    Sending(Receiver<Result<(), String>>),
    Done,
    Failed(String),
}

impl LuxApp {
    fn send(&mut self, ctx: &egui::Context) {
        let text = self.text.trim().to_owned();
        let ctx = ctx.clone();
        let (sender, receiver) = mpsc::channel();

        match thread::Builder::new()
            .name("lux-speech".into())
            .spawn(move || {
                let result = speech::speak(&text);
                let _ = sender.send(result);
                ctx.request_repaint();
            }) {
            Ok(_) => self.status = Status::Sending(receiver),
            Err(error) => self.status = Status::Failed(error.to_string()),
        }
    }

    fn poll_playback(&mut self) {
        if let Status::Sending(receiver) = &self.status {
            match receiver.try_recv() {
                Ok(Ok(())) => self.status = Status::Done,
                Ok(Err(message)) => self.status = Status::Failed(message),
                Err(TryRecvError::Disconnected) => {
                    self.status = Status::Failed("Se interrumpió el envío a Lux.".into());
                }
                Err(TryRecvError::Empty) => {}
            }
        }
    }
}

impl eframe::App for LuxApp {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        self.poll_playback();
        let sending = matches!(self.status, Status::Sending(_));
        let can_send = !sending && !self.text.trim().is_empty();
        let shortcut = can_send
            && ctx.input_mut(|input| input.consume_key(egui::Modifiers::COMMAND, egui::Key::Enter));

        egui::CentralPanel::default()
            .frame(egui::Frame::central_panel(&ctx.style()).inner_margin(24))
            .show(ctx, |ui| {
                ui.horizontal(|ui| {
                    ui.label(RichText::new("Lux").size(30.0).strong());
                    ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                        ui.label(RichText::new("Sharvard · Español").color(MUTED));
                    });
                });
                ui.add_space(16.0);

                let label = ui.label(RichText::new("¿Qué quieres que diga?").strong());
                let editor_height = (ui.available_height() - 86.0).max(85.0);
                egui::ScrollArea::vertical()
                    .max_height(editor_height)
                    .auto_shrink([false, false])
                    .show(ui, |ui| {
                        let editor = ui
                            .add(
                                egui::TextEdit::multiline(&mut self.text)
                                    .desired_width(f32::INFINITY)
                                    .desired_rows(
                                        ((editor_height - 22.0)
                                            / ui.text_style_height(&egui::TextStyle::Body))
                                        .max(4.0) as usize,
                                    )
                                    .margin(egui::Margin::same(10))
                                    .hint_text("Escribe aquí tu mensaje…"),
                            )
                            .labelled_by(label.id);
                        if ctx.input(|input| input.time < 0.1) {
                            editor.request_focus();
                        }
                    });

                ui.add_space(12.0);
                ui.horizontal(|ui| {
                    if sending {
                        ui.spinner();
                        ui.label("Enviando y reproduciendo…");
                    } else {
                        let message = match &self.status {
                            Status::Done => "Reproducción terminada",
                            Status::Failed(_) => "Error al reproducir",
                            _ => "Ctrl + Intro para enviar",
                        };
                        ui.label(RichText::new(message).color(MUTED));
                    }
                    ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                        let button = egui::Button::new(
                            RichText::new("Hacer hablar a Lux")
                                .strong()
                                .color(Color32::from_rgb(11, 30, 25)),
                        )
                        .fill(ACCENT)
                        .min_size(egui::vec2(152.0, 34.0));
                        if ui.add_enabled(can_send, button).clicked() || shortcut {
                            self.send(ctx);
                        }
                    });
                });

                if let Status::Failed(message) = &self.status {
                    ui.add_space(8.0);
                    egui::ScrollArea::vertical().show(ui, |ui| {
                        ui.colored_label(Color32::from_rgb(255, 172, 164), message);
                    });
                }
            });
    }
}
