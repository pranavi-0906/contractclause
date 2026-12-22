const fileInput = document.getElementById('contractUpload');
const fileName = document.getElementById('fileName');
const summaryText = document.getElementById('summaryText');
const exportCsvBtn = document.getElementById('exportCsvBtn');
const exportPdfBtn = document.getElementById('exportPdfBtn');

const apiBaseUrl = 'http://localhost:8001';

fileInput.addEventListener('change', async (event) => {
  const selectedFile = event.target.files?.[0];
  if (!selectedFile) return;

  fileName.textContent = selectedFile.name;
  const formData = new FormData();
  formData.append('file', selectedFile);

  try {
    summaryText.value = 'Uploading and analyzing the contract...';
    const response = await fetch(`${apiBaseUrl}/api/upload`, {
      method: 'POST',
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'Upload failed');
    }

    const resultSummary = data.summary?.summary || data.summary || 'No summary returned.';
    summaryText.value = resultSummary;
    fileName.textContent = `${selectedFile.name} • analyzed`;
  } catch (error) {
    summaryText.value = `Error processing contract: ${error.message}`;
    console.error(error);
  }
});

exportCsvBtn.addEventListener('click', () => {
  const rows = [
    ['Field', 'Value'],
    ['Contract owner', 'Northwind Financial'],
    ['Vendor', 'Orion Systems'],
    ['Effective date', '01 Jul 2026'],
    ['Renewal date', '01 Jul 2027'],
    ['Summary', summaryText.value.replace(/\n/g, ' ')],
  ];

  const csv = rows.map((row) => row.map((cell) => `"${String(cell).replace(/"/g, '""')}"`).join(',')).join('\n');
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = 'contract-summary.csv';
  link.click();
  URL.revokeObjectURL(link.href);
});

exportPdfBtn.addEventListener('click', () => {
  const printWindow = window.open('', '_blank');
  const html = `
    <html>
      <head>
        <title>Contract Summary</title>
        <style>
          body { font-family: Arial, sans-serif; padding: 24px; color: #122033; }
          h2 { margin-bottom: 8px; }
          .meta { color: #53627a; margin-bottom: 20px; }
          pre { white-space: pre-wrap; font-family: Arial, sans-serif; line-height: 1.6; }
        </style>
      </head>
      <body>
        <h2>Application Maintenance Agreement</h2>
        <div class="meta">Vendor: Orion Systems | Client: Northwind Financial | Effective: 01 Jul 2026 | Renewal: 01 Jul 2027</div>
        <pre>${summaryText.value}</pre>
      </body>
    </html>
  `;

  printWindow.document.write(html);
  printWindow.document.close();
  printWindow.focus();
  printWindow.print();
});
