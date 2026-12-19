// ---------- Storage helpers (browser localStorage acts as our "database") ----------
function getUsers() {
  return JSON.parse(localStorage.getItem('users') || '[]');
}
function saveUsers(users) {
  localStorage.setItem('users', JSON.stringify(users));
}
function setError(id, text) {
  document.getElementById(id + 'Error').textContent = text;
  const input = document.getElementById(id);
  if (input) input.classList.toggle('invalid', text !== '');
}
function showMessage(text, type) {
  const box = document.getElementById('message');
  box.textContent = text;
  box.className = 'message show ' + type;
}

// ---------- Validation rules ----------
function isValidEmail(email) {
  return /^\S+@\S+$/.test(email);
}
function isValidPhone(phone) {
  return /^\d{10}$/.test(phone);
}

// ---------- Registration ----------
function handleRegister(e) {
  e.preventDefault();
  const name = document.getElementById('fullName').value;
  const email = document.getElementById('email').value;
  const phone = document.getElementById('phone').value;
  const password = document.getElementById('password').value;
  const confirm = document.getElementById('confirmPassword').value;
  let ok = true;

  if (name === '') { setError('fullName', 'Full name is required'); ok = false; } else setError('fullName', '');

  if (email === '') { setError('email', 'Email is required'); ok = false; }
  else if (!isValidEmail(email)) { setError('email', 'Enter a valid email address'); ok = false; }
  else setError('email', '');

  if (phone === '') { setError('phone', 'Phone number is required'); ok = false; }
  else if (!isValidPhone(phone)) { setError('phone', 'Phone number must be 10 digits'); ok = false; }
  else setError('phone', '');

  if (password === '') { setError('password', 'Password is required'); ok = false; }
  else if (password.length < 8) { setError('password', 'Password must be at least 8 characters'); ok = false; }
  else setError('password', '');

  if (confirm === '') { setError('confirmPassword', 'Please confirm your password'); ok = false; }
  else if (confirm !== password) { setError('confirmPassword', 'Passwords do not match'); ok = false; }
  else setError('confirmPassword', '');

  if (!ok) return;

  const users = getUsers();
  if (users.some(u => u.email === email)) {
    showMessage('An account with this email already exists', 'fail');
    return;
  }
  users.push({ name: name, email: email, phone: phone, password: password });
  saveUsers(users);
  showMessage('Registration successful! Redirecting to login...', 'success');
  setTimeout(() => { window.location.href = 'index.html'; }, 1500);
}

// ---------- Login ----------
function handleLogin(e) {
  e.preventDefault();
  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;
  let ok = true;

  if (email === '') { setError('email', 'Email is required'); ok = false; }
  else if (!isValidEmail(email)) { setError('email', 'Enter a valid email address'); ok = false; }
  else setError('email', '');

  if (password === '') { setError('password', 'Password is required'); ok = false; } else setError('password', '');

  if (!ok) return;

  const user = getUsers().find(u => u.email === email);
  if (!user) { showMessage('No account found with this email', 'fail'); return; }
  if (user.password !== password) { showMessage('Incorrect password', 'fail'); return; }

  sessionStorage.setItem('loggedInUser', JSON.stringify(user));
  window.location.href = 'dashboard.html';
}

// ---------- Forgot password ----------
function handleForgot(e) {
  e.preventDefault();
  const email = document.getElementById('email').value;
  if (email === '') { setError('email', 'Email is required'); return; }
  if (!isValidEmail(email)) { setError('email', 'Enter a valid email address'); return; }
  setError('email', '');
  const exists = getUsers().some(u => u.email === email);
  if (!exists) { showMessage('No account found with this email', 'fail'); return; }
  showMessage('A password reset link has been sent to ' + email, 'success');
}

// ---------- Dashboard ----------
function loadDashboard() {
  const user = JSON.parse(sessionStorage.getItem('loggedInUser') || 'null');
  if (!user) { window.location.href = 'index.html'; return; }
  document.getElementById('welcome').textContent = 'Welcome, ' + user.name + '!';
  document.getElementById('dName').textContent = user.name;
  document.getElementById('dEmail').textContent = user.email;
  document.getElementById('dPhone').textContent = user.phone;
}
function logout() {
  sessionStorage.removeItem('loggedInUser');
  window.location.href = 'index.html';
}
