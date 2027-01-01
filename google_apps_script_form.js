/**
 * DECOON LIGHTS — Simple Sales Entry & Reversal Popup Form (Google Sheets)
 *
 * ONE-TIME SETUP (2 minutes):
 * 1. Import DECOON_Inventory_and_Sales.xlsx into Google Sheets.
 * 2. Go to Extensions -> Apps Script.
 * 3. Delete any default code, paste this ENTIRE file, and click Save.
 * 4. Close Apps Script and refresh your Google Sheet.
 * 5. A new menu "DECOON Sales" will appear at the top!
 */

const INV_SHEET = 'Inventory & Price';
const LED_SHEET = 'Sales Ledger';

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('DECOON Sales')
    .addItem('➕ New Sale Entry', 'openSaleForm')
    .addItem('↩ Reverse a Sale', 'openReverseForm')
    .addToUi();
}

function getCatalogData() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(INV_SHEET);
  const lastRow = sheet.getLastRow();
  if (lastRow < 6) return [];
  const values = sheet.getRange(6, 1, lastRow - 5, 8).getValues();
  return values
    .filter(r => r[0])
    .map(r => ({
      article: String(r[0]),
      name: String(r[2] || ''),
      price: Number(r[4] || 0),
      stock: r[7] === '' ? '' : Number(r[7])
    }));
}

function getNextSaleId() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(LED_SHEET);
  const lastRow = sheet.getLastRow();
  if (lastRow < 6) return 'SALE-0001';
  const ids = sheet.getRange(6, 1, lastRow - 5, 1).getValues().flat();
  let maxNum = 0;
  ids.forEach(id => {
    const m = String(id).match(/SALE-(\d+)/i);
    if (m) maxNum = Math.max(maxNum, parseInt(m[1], 10));
  });
  return 'SALE-' + String(maxNum + 1).padStart(4, '0');
}

function saveSale(payload) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(LED_SHEET);
  const dateVal = payload.date ? new Date(payload.date + 'T00:00:00') : new Date();
  const customer = String(payload.customer || '').trim();
  const phone = String(payload.phone || '').trim();
  const notes = String(payload.notes || '').trim();
  const items = (payload.items || []).filter(it => it.article && Number(it.units) > 0);

  if (!customer) throw new Error('Please enter Customer Name.');
  if (!items.length) throw new Error('Please add at least one model with Units Sold > 0.');

  const saleId = getNextSaleId();

  // Find first empty row starting from row 6
  let targetRow = 6;
  const maxCheck = Math.max(sheet.getLastRow(), 6);
  const colE = sheet.getRange(6, 5, maxCheck - 5 + 1, 1).getValues();
  let found = false;
  for (let i = 0; i < colE.length; i++) {
    if (!colE[i][0]) {
      targetRow = 6 + i;
      found = true;
      break;
    }
  }
  if (!found) targetRow = maxCheck + 1;

  items.forEach((it, idx) => {
    const r = targetRow + idx;
    const units = Number(it.units);
    sheet.getRange(r, 1).setValue(saleId);
    sheet.getRange(r, 2).setValue(dateVal).setNumberFormat('dd-mmm-yyyy');
    sheet.getRange(r, 3).setValue(customer);
    sheet.getRange(r, 4).setNumberFormat('@').setValue(phone);
    sheet.getRange(r, 5).setValue(String(it.article));
    sheet.getRange(r, 6).setValue(units).setNumberFormat('#,##0');
    sheet.getRange(r, 7).setFormula(`=IF(E${r}="","",IFERROR(INDEX('${INV_SHEET}'!$E$6:$E$2000,MATCH(E${r},'${INV_SHEET}'!$A$6:$A$2000,0)),0))`);
    sheet.getRange(r, 8).setFormula(`=IF(OR(F${r}="",G${r}=""),"",F${r}*G${r})`);
    sheet.getRange(r, 9).setValue('SOLD');
    sheet.getRange(r, 10).setValue(notes);
  });

  return { saleId: saleId, count: items.length };
}

function getActiveSalesSummary() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(LED_SHEET);
  const lastRow = sheet.getLastRow();
  if (lastRow < 6) return [];
  const rows = sheet.getRange(6, 1, lastRow - 5, 9).getValues();
  const map = {};
  rows.forEach((r, idx) => {
    const saleId = String(r[0] || '').trim();
    const status = String(r[8] || '').trim().toUpperCase();
    if (!saleId || status !== 'SOLD') return;
    if (!map[saleId]) {
      map[saleId] = {
        saleId: saleId,
        date: r[1] ? Utilities.formatDate(new Date(r[1]), Session.getScriptTimeZone(), 'dd-MMM-yyyy') : '',
        customer: String(r[2] || ''),
        phone: String(r[3] || ''),
        items: []
      };
    }
    map[saleId].items.push(`${r[4]} (×${r[5]})`);
  });
  return Object.values(map).reverse().slice(0, 50);
}

function reverseSale(saleId, reason) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(LED_SHEET);
  const lastRow = sheet.getLastRow();
  if (lastRow < 6) throw new Error('Sales Ledger is empty.');
  const rows = sheet.getRange(6, 1, lastRow - 5, 10).getValues();
  const todayStr = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'dd-MMM-yyyy');
  const noteText = `REVERSED on ${todayStr}` + (reason ? `: ${reason}` : '');
  let changed = 0;

  rows.forEach((r, idx) => {
    if (String(r[0] || '').trim().toUpperCase() === String(saleId || '').trim().toUpperCase()
        && String(r[8] || '').trim().toUpperCase() === 'SOLD') {
      const rowNum = 6 + idx;
      sheet.getRange(rowNum, 9).setValue('REVERSED');
      const existing = String(r[9] || '').trim();
      sheet.getRange(rowNum, 10).setValue(existing ? `${existing} | ${noteText}` : noteText);
      changed++;
    }
  });

  if (!changed) throw new Error(`No active SOLD entries found for ${saleId}.`);
  return { saleId: saleId, changed: changed };
}

function openSaleForm() {
  const catalog = JSON.stringify(getCatalogData());
  const today = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd');
  const html = HtmlService.createHtmlOutput(`
<!DOCTYPE html>
<html>
<head>
  <base target="_top">
  <style>
    body { font-family: Arial, sans-serif; padding: 14px; color: #0f172a; background: #f8fafc; margin: 0; }
    h2 { margin: 0 0 12px; font-size: 18px; color: #1b263b; }
    .row { display: flex; gap: 10px; margin-bottom: 10px; }
    .field { flex: 1; }
    label { display: block; font-size: 12px; font-weight: bold; margin-bottom: 4px; color: #334155; }
    input { width: 100%; padding: 8px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 13px; box-sizing: border-box; }
    table { width: 100%; border-collapse: collapse; margin-top: 8px; background: #fff; border-radius: 6px; overflow: hidden; }
    th { background: #1b263b; color: #fff; font-size: 12px; padding: 8px; text-align: left; }
    td { padding: 6px; border-bottom: 1px solid #e2e8f0; vertical-align: middle; font-size: 12px; }
    .btn { padding: 9px 14px; border: none; border-radius: 6px; font-weight: bold; cursor: pointer; font-size: 13px; }
    .btn-add { background: #e2e8f0; color: #0f172a; margin-top: 8px; }
    .btn-save { background: #16a34a; color: #fff; width: 100%; padding: 12px; font-size: 15px; margin-top: 12px; }
    .btn-del { background: #fee2e2; color: #991b1b; padding: 4px 8px; border-radius: 4px; border: none; cursor: pointer; }
    .total { text-align: right; font-weight: bold; font-size: 15px; margin-top: 10px; color: #1b263b; }
    .msg { margin-top: 10px; font-weight: bold; text-align: center; }
    .err { color: #b91c1c; }
    .ok { color: #15803d; }
  </style>
</head>
<body>
  <h2>➕ New Sale Entry</h2>
  <div class="row">
    <div class="field"><label>Date *</label><input type="date" id="date" value="${today}"></div>
    <div class="field"><label>Customer Name *</label><input type="text" id="customer" placeholder="e.g. Rajesh Kumar"></div>
    <div class="field"><label>Phone Number</label><input type="text" id="phone" placeholder="e.g. 98144 41802"></div>
  </div>
  <div class="row">
    <div class="field"><label>Bill No. / Notes (Optional)</label><input type="text" id="notes" placeholder="Optional note"></div>
  </div>

  <datalist id="models"></datalist>
  <table>
    <thead>
      <tr>
        <th style="width:36%;">Model / Article No.</th>
        <th style="width:26%;">Product (Auto)</th>
        <th style="width:12%;">Stock</th>
        <th style="width:10%;">Units *</th>
        <th style="width:12%;">Amount</th>
        <th style="width:4%;"></th>
      </tr>
    </thead>
    <tbody id="items"></tbody>
  </table>
  <button class="btn btn-add" onclick="addRow()">+ Add Another Model</button>
  <div class="total" id="total">Grand Total: ₹0</div>
  <button class="btn btn-save" id="saveBtn" onclick="submitSale()">SAVE SALE TO LEDGER</button>
  <div class="msg" id="msg"></div>

  <script>
    const CATALOG = ${catalog};
    const BY_ART = {};
    const dl = document.getElementById('models');
    CATALOG.forEach(c => {
      BY_ART[c.article] = c;
      const opt = document.createElement('option');
      opt.value = c.article;
      opt.textContent = c.name + (c.price ? ' (₹' + c.price + ')' : '');
      dl.appendChild(opt);
    });

    function addRow() {
      const tr = document.createElement('tr');
      tr.innerHTML = \`
        <td><input list="models" class="art" placeholder="Type to search..." oninput="recalc()"></td>
        <td class="pname" style="color:#475569;">—</td>
        <td class="stock" style="text-align:center;font-weight:bold;">—</td>
        <td><input type="number" min="1" value="1" class="units" oninput="recalc()"></td>
        <td class="amt" style="text-align:right;font-weight:bold;">₹0</td>
        <td><button class="btn-del" onclick="this.closest('tr').remove();recalc();">×</button></td>
      \`;
      document.getElementById('items').appendChild(tr);
    }

    function recalc() {
      let grand = 0;
      document.querySelectorAll('#items tr').forEach(tr => {
        const art = tr.querySelector('.art').value.trim();
        const units = Number(tr.querySelector('.units').value) || 0;
        const info = BY_ART[art];
        if (info) {
          tr.querySelector('.pname').textContent = info.name;
          tr.querySelector('.stock').textContent = info.stock === '' ? 'Not Set' : info.stock;
          const amt = info.price * units;
          tr.querySelector('.amt').textContent = '₹' + amt.toLocaleString('en-IN');
          grand += amt;
        } else {
          tr.querySelector('.pname').textContent = art ? 'Not found' : '—';
          tr.querySelector('.stock').textContent = '—';
          tr.querySelector('.amt').textContent = '₹0';
        }
      });
      document.getElementById('total').textContent = 'Grand Total: ₹' + grand.toLocaleString('en-IN');
    }

    function submitSale() {
      const msg = document.getElementById('msg');
      const btn = document.getElementById('saveBtn');
      const items = [];
      document.querySelectorAll('#items tr').forEach(tr => {
        const art = tr.querySelector('.art').value.trim();
        const units = Number(tr.querySelector('.units').value) || 0;
        if (art && units > 0) items.push({ article: art, units: units });
      });
      const payload = {
        date: document.getElementById('date').value,
        customer: document.getElementById('customer').value,
        phone: document.getElementById('phone').value,
        notes: document.getElementById('notes').value,
        items: items
      };
      btn.disabled = true;
      btn.textContent = 'Saving...';
      msg.className = 'msg';
      msg.textContent = '';

      google.script.run
        .withSuccessHandler(res => {
          msg.className = 'msg ok';
          msg.textContent = 'Saved ' + res.saleId + ' (' + res.count + ' item(s))! Stock updated automatically.';
          document.getElementById('customer').value = '';
          document.getElementById('phone').value = '';
          document.getElementById('notes').value = '';
          document.getElementById('items').innerHTML = '';
          addRow();
          recalc();
          btn.disabled = false;
          btn.textContent = 'SAVE SALE TO LEDGER';
        })
        .withFailureHandler(err => {
          msg.className = 'msg err';
          msg.textContent = err.message;
          btn.disabled = false;
          btn.textContent = 'SAVE SALE TO LEDGER';
        })
        .saveSale(payload);
    }

    addRow();
    addRow();
  </script>
</body>
</html>
  `).setWidth(760).setHeight(540);
  SpreadsheetApp.getUi().showModalDialog(html, 'DECOON Lights — New Sale Entry');
}

function openReverseForm() {
  const sales = JSON.stringify(getActiveSalesSummary());
  const html = HtmlService.createHtmlOutput(`
<!DOCTYPE html>
<html>
<head>
  <base target="_top">
  <style>
    body { font-family: Arial, sans-serif; padding: 14px; color: #0f172a; background: #f8fafc; margin: 0; }
    h2 { margin: 0 0 10px; font-size: 18px; color: #991b1b; }
    label { display: block; font-size: 12px; font-weight: bold; margin: 10px 0 4px; color: #334155; }
    select, input { width: 100%; padding: 8px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 13px; box-sizing: border-box; }
    .btn { background: #dc2626; color: #fff; border: none; border-radius: 6px; padding: 11px; width: 100%; font-weight: bold; font-size: 14px; margin-top: 14px; cursor: pointer; }
    .msg { margin-top: 10px; font-weight: bold; text-align: center; }
    .ok { color: #15803d; }
    .err { color: #b91c1c; }
  </style>
</head>
<body>
  <h2>↩ Reverse / Undo a Sale</h2>
  <p style="font-size:12px;color:#475569;margin:0 0 8px;">Select the wrong sale below. Its stock units will be automatically added back to Inventory.</p>
  <label>Select Sale to Reverse *</label>
  <select id="saleId"></select>
  <label>Reason (Optional)</label>
  <input type="text" id="reason" placeholder="e.g. Entered wrong quantity / Customer cancelled">
  <button class="btn" id="revBtn" onclick="doReverse()">REVERSE THIS SALE</button>
  <div class="msg" id="msg"></div>

  <script>
    const SALES = ${sales};
    const sel = document.getElementById('saleId');
    if (!SALES.length) {
      const opt = document.createElement('option');
      opt.value = '';
      opt.textContent = 'No active SOLD entries found';
      sel.appendChild(opt);
      document.getElementById('revBtn').disabled = true;
    } else {
      SALES.forEach(s => {
        const opt = document.createElement('option');
        opt.value = s.saleId;
        opt.textContent = s.saleId + ' | ' + s.date + ' | ' + s.customer + ' — ' + s.items.join(', ');
        sel.appendChild(opt);
      });
    }

    function doReverse() {
      const id = sel.value;
      if (!id) return;
      const msg = document.getElementById('msg');
      const btn = document.getElementById('revBtn');
      btn.disabled = true;
      btn.textContent = 'Reversing...';
      google.script.run
        .withSuccessHandler(res => {
          msg.className = 'msg ok';
          msg.textContent = 'Reversed ' + res.saleId + ' (' + res.changed + ' row(s)). Stock restored automatically!';
          btn.textContent = 'DONE';
        })
        .withFailureHandler(err => {
          msg.className = 'msg err';
          msg.textContent = err.message;
          btn.disabled = false;
          btn.textContent = 'REVERSE THIS SALE';
        })
        .reverseSale(id, document.getElementById('reason').value);
    }
  </script>
</body>
</html>
  `).setWidth(560).setHeight(320);
  SpreadsheetApp.getUi().showModalDialog(html, 'DECOON Lights — Reverse a Sale');
}
