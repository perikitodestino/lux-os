import { useEffect, useRef, useState } from 'react';
import { Chart, LineController, LineElement, PointElement, LinearScale, Tooltip } from 'chart.js';

Chart.register(LineController, LineElement, PointElement, LinearScale, Tooltip);

const HOUR = 60 * 60_000;
const RANGES = [
  { hours: 1, label: '1 hora', step: 10 * 60_000 },
  { hours: 6, label: '6 horas', step: HOUR },
  { hours: 24, label: '24 horas', step: 4 * HOUR },
  { hours: 168, label: '7 días', step: 24 * HOUR },
];
const METRICS = [
  { key: 'temperature', name: 'Temperatura', unit: '°C', line: '#ad4720', theme: 'warm' },
  { key: 'humidity', name: 'Humedad relativa', unit: '%', line: '#176d72', theme: 'cool' },
];
const clock = new Intl.DateTimeFormat('es-ES', { hour: '2-digit', minute: '2-digit' });
const shortDate = new Intl.DateTimeFormat('es-ES', { day: 'numeric', month: 'short' });
const fullDate = new Intl.DateTimeFormat('es-ES', { dateStyle: 'medium', timeStyle: 'short' });
const number = new Intl.NumberFormat('es-ES', { maximumFractionDigits: 1 });

function Metric({ metric, reading }) {
  return (
    <article className={`metric ${metric.theme}`}>
      <p className="metric-name">{metric.name}</p>
      <p className="metric-value">
        {reading ? number.format(reading[metric.key]) : '—'}
        <span>{metric.unit}</span>
      </p>
    </article>
  );
}

function Graph({ metric, samples, since, until, range, loaded }) {
  const canvas = useRef(null);

  useEffect(() => {
    if (!samples.length || !canvas.current) return;
    const points = [];
    for (const sample of samples) {
      const previous = points.at(-1);
      if (previous && sample.timestamp - previous.x > 15 * 60_000) {
        points.push({ x: previous.x + 10 * 60_000, y: null });
      }
      points.push({ x: sample.timestamp, y: sample[metric.key] });
    }
    const graph = new Chart(canvas.current, {
      type: 'line',
      data: {
        datasets: [{
          label: metric.name,
          data: points,
          borderColor: metric.line,
          pointBackgroundColor: metric.line,
          pointBorderColor: '#ffffff',
          pointBorderWidth: 1.5,
          borderWidth: 2,
          pointRadius: points.length > 100 ? 0 : 4,
          pointHoverRadius: 6,
          pointHitRadius: 12,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,
        interaction: { intersect: false, mode: 'nearest', axis: 'x' },
        scales: {
          x: {
            type: 'linear',
            min: since,
            max: until,
            grid: { color: '#edf0ed' },
            ticks: {
              stepSize: range.step,
              maxTicksLimit: 9,
              maxRotation: 0,
              includeBounds: false,
              color: '#57625a',
              callback: value => range.hours >= 168 ? shortDate.format(value) : clock.format(value),
            },
          },
          y: {
            grace: '14%',
            grid: { color: '#edf0ed' },
            ticks: { color: '#57625a', maxTicksLimit: 6, callback: value => `${number.format(value)} ${metric.unit}` },
          },
        },
        plugins: {
          tooltip: {
            backgroundColor: '#1d2b24',
            padding: 11,
            callbacks: {
              title: entries => fullDate.format(entries[0].parsed.x),
              label: entry => `${number.format(entry.parsed.y)} ${metric.unit}`,
            },
          },
        },
      },
    });
    return () => graph.destroy();
  }, [metric, samples, since, until, range]);

  return (
    <article className="chart-card">
      <h3><span className={`swatch ${metric.theme}`} />{metric.name}</h3>
      <div className="chart">
        {samples.length > 0
          ? <canvas ref={canvas} role="img" aria-label={`Gráfica de ${metric.name.toLowerCase()}`} />
          : <p className="empty">{loaded ? 'Sin lecturas en este tramo' : 'Cargando lecturas…'}</p>}
      </div>
    </article>
  );
}

export default function Dashboard() {
  const [range, setRange] = useState(RANGES[0]);
  const [viewEnd, setViewEnd] = useState(null);
  const [payload, setPayload] = useState(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    const params = new URLSearchParams({ duration: String(range.hours * HOUR) });
    if (viewEnd !== null) params.set('until', String(viewEnd));
    const connection = new EventSource(`/api/live?${params}`);
    connection.onmessage = event => {
      setPayload(JSON.parse(event.data));
      setError(false);
    };
    connection.onerror = () => setError(true);
    return () => connection.close();
  }, [range, viewEnd]);

  const latest = payload?.latest;
  const samples = payload?.samples ?? [];
  const collector = payload?.collector;
  const end = payload?.until ?? 0;
  const start = payload?.since ?? 0;
  const stale = latest && payload.now - latest.timestamp > payload.interval + 90_000;
  const status = error ? 'Panel sin conexión' : collector?.error ?? (stale ? 'Lectura atrasada' : latest ? 'Sensor conectado' : 'Esperando primera lectura');
  const statusClass = error || stale || collector?.error ? 'warning' : latest ? 'online' : 'waiting';

  function moveWindow(direction) {
    const next = (viewEnd ?? end) + direction * range.hours * HOUR;
    setViewEnd(next >= Date.now() ? null : next);
  }

  return (
    <main className="page">
      <header className="top">
        <a className="brand" href="/" aria-label="Pico Clima, inicio">
          <span className="brand-mark" aria-hidden="true"><i /><i /><i /></span>
          <span>Pico Clima</span>
        </a>
        <span className={`status ${statusClass}`} role="status">{status}</span>
      </header>

      <section className="overview" aria-labelledby="overview-heading">
        <div className="section-title">
          <div>
            <h1 id="overview-heading">Temperatura y humedad</h1>
            <p>Raspberry Pi Pico WH · DHT11 · Una lectura cada 10 min</p>
          </div>
        </div>
        <div className="metrics">
          {METRICS.map(metric => <Metric key={metric.key} metric={metric} reading={latest} />)}
        </div>
        <div className="timestamps">
          <span>Última lectura <strong>{latest ? fullDate.format(latest.timestamp) : '—'}</strong></span>
          <span>{collector?.error ? 'Próximo intento' : 'Próxima lectura'} <strong>{collector?.nextAt ? clock.format(collector.nextAt) : '—'}</strong></span>
        </div>
      </section>

      <section className="history" aria-labelledby="history-heading">
        <div className="history-header">
          <h2 id="history-heading">Historial</h2>
          <div className="ranges" role="group" aria-label="Intervalo de las gráficas">
            {RANGES.map(item => (
              <button key={item.hours} type="button" aria-pressed={range === item} onClick={() => setRange(item)}>
                {item.label}
              </button>
            ))}
          </div>
        </div>
        <div className="timeline">
          <p>{payload ? `${fullDate.format(start)} – ${fullDate.format(end)}` : '—'}</p>
          <div className="navigate" role="group" aria-label="Mover el tramo">
            <button type="button" disabled={!payload} onClick={() => moveWindow(-1)}>Anterior</button>
            <button type="button" disabled={viewEnd === null} onClick={() => moveWindow(1)}>Siguiente</button>
            <button type="button" disabled={viewEnd === null} onClick={() => setViewEnd(null)}>Ahora</button>
          </div>
        </div>
        <div className="graphs">
          {METRICS.map(metric => <Graph key={metric.key} metric={metric} samples={samples} since={start} until={end} range={range} loaded={Boolean(payload)} />)}
        </div>
        <details className="readings">
          <summary>Lecturas del tramo <span>{samples.length}</span></summary>
          {samples.length > 0
            ? <div className="table-scroll">
                <table>
                  <thead><tr><th scope="col">Fecha y hora</th><th scope="col">Temperatura</th><th scope="col">Humedad relativa</th></tr></thead>
                  <tbody>{[...samples].reverse().map(sample => (
                    <tr key={sample.timestamp}>
                      <td><time dateTime={new Date(sample.timestamp).toISOString()}>{fullDate.format(sample.timestamp)}</time></td>
                      <td>{number.format(sample.temperature)} °C</td>
                      <td>{number.format(sample.humidity)} %</td>
                    </tr>
                  ))}</tbody>
                </table>
              </div>
            : <p className="table-empty">Sin lecturas en este tramo</p>}
        </details>
      </section>
    </main>
  );
}
