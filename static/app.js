const input = document.querySelector('#fileInput');
const choose = document.querySelector('#chooseButton');
const drop = document.querySelector('#dropZone');
const report = document.querySelector('#report');
const loading = document.querySelector('#loading');
const errorBox = document.querySelector('#error');

choose.addEventListener('click', () => input.click());
input.addEventListener('change', () => input.files[0] && analyze(input.files[0]));
['dragenter', 'dragover'].forEach(name => drop.addEventListener(name, event => {
  event.preventDefault(); drop.classList.add('dragging');
}));
['dragleave', 'drop'].forEach(name => drop.addEventListener(name, event => {
  event.preventDefault(); drop.classList.remove('dragging');
}));
drop.addEventListener('drop', event => event.dataTransfer.files[0] && analyze(event.dataTransfer.files[0]));
document.querySelector('#again').addEventListener('click', () => {
  report.classList.add('hidden'); drop.classList.remove('hidden'); input.value = '';
});

const setText = (selector, value) => document.querySelector(selector).textContent = value;

async function analyze(file) {
  errorBox.classList.add('hidden'); report.classList.add('hidden'); loading.classList.remove('hidden');
  const body = new FormData(); body.append('file', file);
  try {
    const response = await fetch('/api/analyze', {method: 'POST', body});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Analysis failed.');
    setText('#filename', data.filename); setText('#score', data.risk_score);
    setText('#claimed', data.stated_extension); setText('#detected', data.detected_type);
    setText('#size', new Intl.NumberFormat().format(data.size) + ' bytes');
    setText('#level', data.risk_level.toUpperCase()); setText('#magic', data.magic_hex);
    setText('#hash', data.sha256); setText('#privacy', '✓ ' + data.privacy);
    document.querySelector('#level').className = 'badge ' + data.risk_level;
    document.querySelector('#riskbar').style.width = data.risk_score + '%';
    document.querySelector('#warnings').innerHTML = data.warnings.map(w => `<li>${escapeHtml(w)}</li>`).join('');
    drop.classList.add('hidden'); report.classList.remove('hidden');
  } catch (error) {
    errorBox.textContent = error.message; errorBox.classList.remove('hidden');
  } finally { loading.classList.add('hidden'); }
}

function escapeHtml(value) {
  const el = document.createElement('div'); el.textContent = value; return el.innerHTML;
}
