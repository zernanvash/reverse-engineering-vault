const { app, BrowserWindow } = require('electron');
const path = require('path');
const fs = require('fs');

console.log('INDEX.JS START');

app.whenReady().then(() => {
  console.log('APP READY');
  const w = new BrowserWindow({
    width: 1200,
    height: 700,
    show: false,
    webPreferences: {
      nodeIntegration: false,
      devTools: false,
      contextIsolation: true,
      sandbox: false,
      webSecurity: false
    }
  });

  w.on('page-title-updated', (event, title) => {
    console.log('PAGE TITLE UPDATED:', title.substring(0, 100));
    if (title.startsWith('DUMP_DATA:')) {
      const jsonStr = title.substring('DUMP_DATA:'.length);
      fs.writeFileSync('/tmp/extracted_wasm_data.json', jsonStr);
      console.log('WROTE /tmp/extracted_wasm_data.json SUCCESSFULLY!');
      setTimeout(() => process.exit(0), 200);
    }
  });

  w.loadFile(path.join(__dirname, 'safe.html'));
});
