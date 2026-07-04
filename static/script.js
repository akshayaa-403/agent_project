document.getElementById('agent-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const requestText = document.getElementById('request-input').value.trim();
    if (!requestText) return;

    // Show loading, hide previous results
    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';

    try {
        const response = await fetch('/agent', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ request: requestText })
        });

        if (!response.ok) {
            throw new Error(`HTTP error ${response.status}`);
        }

        const data = await response.json();

        // Populate results
        document.getElementById('plan-display').textContent = JSON.stringify(data.plan, null, 2);
        document.getElementById('results-display').textContent = JSON.stringify(data.results, null, 2);
        document.getElementById('reflection-display').textContent = data.reflection;

        // Set download link
        const filename = data.document_path.split('\\').pop().split('/').pop();
        document.getElementById('download-link').href = `/download/${filename}`;

        document.getElementById('results').style.display = 'block';
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
});