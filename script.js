// ========== Password Generator ==========
const lengthSlider = document.getElementById('length');
const lengthValue = document.getElementById('lengthValue');
const generatedPassword = document.getElementById('generatedPassword');
const generateBtn = document.getElementById('generateBtn');
const copyBtn = document.getElementById('copyBtn');

lengthSlider.addEventListener('input', () => {
  lengthValue.textContent = lengthSlider.value;
});

function generatePassword() {
  const length = +lengthSlider.value;
  const useUpper = document.getElementById('uppercase').checked;
  const useLower = document.getElementById('lowercase').checked;
  const useNumbers = document.getElementById('numbers').checked;
  const useSymbols = document.getElementById('symbols').checked;

  let chars = '';
  if (useUpper) chars += 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  if (useLower) chars += 'abcdefghijklmnopqrstuvwxyz';
  if (useNumbers) chars += '0123456789';
  if (useSymbols) chars += '!@#$%^&*()_+-=[]{}|;:,.<>?';

  if (!chars) {
    alert('Please select at least one character type!');
    return;
  }

  let password = '';
  for (let i = 0; i < length; i++) {
    password += chars.charAt(Math.floor(Math.random() * chars.length));
  }

  generatedPassword.value = password;
  document.getElementById('passwordToSave').value = password;
}

generateBtn.addEventListener('click', generatePassword);

// Generate one on load
generatePassword();

// Copy password
copyBtn.addEventListener('click', () => {
  if (!generatedPassword.value) return;
  navigator.clipboard.writeText(generatedPassword.value);
  copyBtn.textContent = '✅';
  setTimeout(() => copyBtn.textContent = '📋', 1500);
});

// ========== Vault (localStorage) ==========
const VAULT_KEY = 'passforge_vault';

function getVault() {
  return JSON.parse(localStorage.getItem(VAULT_KEY) || '{}');
}

function saveVault(vault) {
  localStorage.setItem(VAULT_KEY, JSON.stringify(vault));
  renderVault();
}

function renderVault() {
  const vault = getVault();
  const list = document.getElementById('vaultList');
  
  if (Object.keys(vault).length === 0) {
    list.innerHTML = '<p class="empty">No passwords saved yet.</p>';
    return;
  }

  list.innerHTML = '';
  for (const [key, item] of Object.entries(vault)) {
    const div = document.createElement('div');
    div.className = 'vault-item';
    div.innerHTML = `
      <div class="info">
        <div class="service">${item.service}</div>
        <div class="username">${item.username}</div>
      </div>
      <div class="actions">
        <button onclick="copyPassword('${key}')">Copy</button>
        <button onclick="deletePassword('${key}')">Delete</button>
      </div>
    `;
    list.appendChild(div);
  }
}

document.getElementById('saveBtn').addEventListener('click', () => {
  const service = document.getElementById('service').value.trim();
  const username = document.getElementById('username').value.trim();
  const password = document.getElementById('passwordToSave').value.trim();

  if (!service || !password) {
    alert('Service name and Password are required!');
    return;
  }

  const vault = getVault();
  const key = service.toLowerCase();
  
  vault[key] = { service, username, password };
  saveVault(vault);

  // Clear inputs
  document.getElementById('service').value = '';
  document.getElementById('username').value = '';
  document.getElementById('passwordToSave').value = '';
  
  alert('Password saved successfully!');
});

window.copyPassword = function(key) {
  const vault = getVault();
  navigator.clipboard.writeText(vault[key].password);
  alert('Password copied!');
};

window.deletePassword = function(key) {
  if (!confirm('Delete this password?')) return;
  const vault = getVault();
  delete vault[key];
  saveVault(vault);
};

document.getElementById('clearVaultBtn').addEventListener('click', () => {
  if (confirm('Are you sure you want to delete ALL passwords?')) {
    localStorage.removeItem(VAULT_KEY);
    renderVault();
  }
});

// Load vault on start
renderVault();
