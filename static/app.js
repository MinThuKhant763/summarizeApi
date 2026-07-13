const form = document.querySelector('#summary-form');
const result = document.querySelector('#result');
const button = document.querySelector('#submit-button');
const healthCard = document.querySelector('#health-card');
const healthTitle = document.querySelector('#health-title');
const healthCopy = document.querySelector('#health-copy');

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>'"]/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;'
  }[char]));
}

async function checkHealth() {
  try {
    const response = await fetch('/health');
    const data = await response.json();
    healthCard.classList.toggle('healthy', response.ok);
    healthCard.classList.toggle('unhealthy', !response.ok);
    healthTitle.textContent = response.ok ? 'API is healthy' : 'API needs attention';
    healthCopy.textContent = response.ok
      ? `Environment: ${data.environment}`
      : (data.error || 'Health check failed.');
  } catch (error) {
    healthCard.classList.add('unhealthy');
    healthTitle.textContent = 'API unavailable';
    healthCopy.textContent = error.message;
  }
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  button.disabled = true;
  button.textContent = 'Processing…';
  result.className = 'empty-state';
  result.textContent = 'Extracting text and generating summary. This can take a minute for larger PDFs.';

  const formData = new FormData(form);
  const apiKey = formData.get('apiKey');
  formData.delete('apiKey');

  try {
    const response = await fetch('/summarize', {
      method: 'POST',
      headers: { 'X-API-Key': apiKey },
      body: formData
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Summarization failed.');

    result.className = '';
    result.innerHTML = `
      <div class="meta">
        <span><strong>Document:</strong> ${escapeHtml(data.documentID)}</span>
        <span><strong>Summary file:</strong> ${escapeHtml(data.summary_file)}</span>
      </div>
      <div class="summary">${escapeHtml(data.summary_content)}</div>
    `;
  } catch (error) {
    result.className = 'error';
    result.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = 'Generate summary';
  }
});

checkHealth();
