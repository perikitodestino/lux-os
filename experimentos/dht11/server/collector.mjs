import { readFile } from 'node:fs/promises';
import { isIPv4 } from 'node:net';
import { join } from 'node:path';
import { dataDir, INTERVAL, RETRY_INTERVAL, latestReading, saveReading, saveStatus } from '../src/lib/store.mjs';

const STATUS_INTERVAL = 1000;
const PAUSED = 'Medición pausada';

async function deviceAddress() {
  let device;
  try {
    device = JSON.parse(await readFile(join(dataDir, 'device.json'), 'utf8'));
  } catch (error) {
    throw new Error(error.code === 'ENOENT' ? 'Pico pendiente de configurar' : 'Configuración de la Pico inválida');
  }
  if (!isIPv4(device.ip)) throw new Error('Dirección de la Pico inválida');
  return `http://${device.ip}:8080`;
}

async function requestDevice(address, path, timeout) {
  try {
    return await fetch(address + path, { signal: AbortSignal.timeout(timeout), redirect: 'error' });
  } catch {
    throw new Error('La Pico no responde por Wi-Fi');
  }
}

async function isPaused(address) {
  const response = await requestDevice(address, '/status', 2500);
  if (!response.ok) throw new Error('El estado de la Pico no está disponible');
  const { paused } = await response.json();
  if (typeof paused !== 'boolean') throw new Error('Estado de la Pico inválido');
  return paused;
}

async function measure(address) {
  const response = await requestDevice(address, '/dht11', 6000);
  if (response.status === 409) {
    const result = await response.json();
    if (result.status === 'paused') return null;
  }
  if (!response.ok) throw new Error(response.status === 503 ? 'El DHT11 no ha dado una lectura' : 'Respuesta HTTP inesperada de la Pico');

  const { sensor, temperature, humidity } = await response.json();
  if (sensor !== 'DHT11-GP16' || !Number.isFinite(temperature) || temperature < -40 || temperature > 80 ||
      !Number.isFinite(humidity) || humidity < 0 || humidity > 100) {
    throw new Error('Lectura del sensor inválida');
  }
  return { temperature, humidity };
}

export function startCollector() {
  let dueAt = (latestReading()?.timestamp ?? 0) + INTERVAL;
  let measurementError = null;
  let published;

  function publish(nextAt, error) {
    if (published?.nextAt === nextAt && published.error === error) return;
    if (error && published?.error !== error) console.warn(`[DHT11] ${error}`);
    saveStatus(Date.now(), nextAt, error);
    published = { nextAt, error };
  }

  async function check() {
    try {
      const address = await deviceAddress();
      if (await isPaused(address)) {
        publish(0, PAUSED);
        return;
      }

      if (Date.now() >= dueAt) {
        try {
          const reading = await measure(address);
          if (!reading) {
            publish(0, PAUSED);
            return;
          }
          const timestamp = Date.now();
          saveReading(timestamp, reading.temperature, reading.humidity);
          dueAt = timestamp + INTERVAL;
          measurementError = null;
          console.log(`[DHT11] ${new Date(timestamp).toISOString()} ${reading.temperature} °C, ${reading.humidity} %`);
        } catch (error) {
          dueAt = Date.now() + RETRY_INTERVAL;
          measurementError = error.message;
        }
      }
      publish(dueAt, measurementError);
    } catch (error) {
      publish(0, error.message);
    } finally {
      setTimeout(check, STATUS_INTERVAL);
    }
  }

  void check();
}
