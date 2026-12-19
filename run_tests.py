"""
Executes every test case against the running app (http://localhost:8080) in a real
Chrome browser and records the ACTUAL result. Run:  python3 run_tests.py
Output: results.json  (used to build the Excel / Word reports)
"""
import json, time
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080/"
NAME, EMAIL, PHONE, PWD = "Rahul Sharma", "rahul.sharma@example.com", "9876543210", "Test@1234"

def fill_reg(p, name=NAME, email=EMAIL, phone=PHONE, pwd=PWD, conf=None):
    p.fill("#fullName", name); p.fill("#email", email); p.fill("#phone", phone)
    p.fill("#password", pwd); p.fill("#confirmPassword", pwd if conf is None else conf)

def err(p, f): return p.inner_text(f"#{f}Error").strip()
def msg(p):
    el = p.query_selector("#message.show")
    return el.inner_text().strip() if el else ""
def users(p): return json.loads(p.evaluate("localStorage.getItem('users')") or "[]")
def seed(p, lst=None):
    p.goto(BASE + "index.html")
    lst = lst if lst is not None else [dict(name=NAME, email=EMAIL, phone=PHONE, password=PWD)]
    p.evaluate("u => localStorage.setItem('users', JSON.stringify(u))", lst)
def login(p, email, pwd):
    p.goto(BASE + "index.html"); p.fill("#email", email); p.fill("#password", pwd); p.click("#loginBtn")
def register(p, **kw):
    p.goto(BASE + "register.html"); fill_reg(p, **kw); p.click("#registerBtn")

T = []  # test registry
def tc(id, module, scenario, technique, kind, why, steps, data, expected, priority="Medium"):
    def deco(fn):
        T.append(dict(id=id, module=module, scenario=scenario, technique=technique, type=kind, why=why,
                      steps=steps, data=data, expected=expected, priority=priority, fn=fn)); return fn
    return deco

# ------------------------------ REGISTRATION ------------------------------
@tc("TC01","Registration","Register with all valid details","Functional / Positive","Positive",
    "Proves the main happy path works; if this fails nothing else matters.",
    "1. Open register.html\n2. Enter all valid data\n3. Click Register",
    f"Name: {NAME}\nEmail: {EMAIL}\nPhone: {PHONE}\nPassword: {PWD}\nConfirm: {PWD}",
    "Success message 'Registration successful!' appears, user is saved and page redirects to login page.","High")
def _(p):
    register(p); m = msg(p); p.wait_for_url("**/index.html", timeout=4000)
    ok = "Registration successful" in m and len(users(p)) == 1
    return f"Message shown: '{m}'. Redirected to {p.url.split('/')[-1]}. Users saved: {len(users(p))}.", ok

@tc("TC02","Registration","Submit registration form with all fields empty","Validation / Negative","Negative",
    "Checks required-field validation so blank accounts cannot be created.",
    "1. Open register.html\n2. Leave every field empty\n3. Click Register","All fields empty",
    "Required-field error shown under each of the 5 fields; no account created.","High")
def _(p):
    p.goto(BASE+"register.html"); p.click("#registerBtn")
    e = {f: err(p,f) for f in ["fullName","email","phone","password","confirmPassword"]}
    ok = all(e.values()) and users(p) == []
    return "Errors: " + "; ".join(f"{k}='{v}'" for k,v in e.items()) + f". Users saved: {len(users(p))}.", ok

@tc("TC03","Registration","Email without '@' symbol","Equivalence Partitioning / Negative","Negative",
    "Invalid-email partition 1: missing @ must be rejected.",
    "1. Open register.html\n2. Enter valid data but change email\n3. Click Register","Email: rahul.sharma.example.com",
    "Error 'Enter a valid email address' shown; no account created.","High")
def _(p):
    register(p, email="rahul.sharma.example.com"); e = err(p,"email")
    return f"Email error: '{e}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC04","Registration","Email with nothing after '@'","Equivalence Partitioning / Negative","Negative",
    "Invalid-email partition 2: missing domain must be rejected.",
    "1. Open register.html\n2. Enter valid data but change email\n3. Click Register","Email: rahul@",
    "Error 'Enter a valid email address' shown; no account created.","High")
def _(p):
    register(p, email="rahul@"); e = err(p,"email")
    return f"Email error: '{e}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC05","Registration","Email without a domain extension (no dot)","Equivalence Partitioning / Negative","Negative",
    "Invalid-email partition 3: 'name@domain' has no .com/.in etc. and is not a real address.",
    "1. Open register.html\n2. Enter valid data but change email\n3. Click Register","Email: rahul@example",
    "Error 'Enter a valid email address' shown; no account created.","Medium")
def _(p):
    register(p, email="rahul@example"); e = err(p,"email"); m = msg(p)
    return f"Email error: '{e}'. Message: '{m}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC06","Registration","Phone number with 9 digits (just below limit)","Boundary Value Analysis / Negative","Negative",
    "BVA: lower invalid boundary (min valid length is 10).",
    "1. Open register.html\n2. Enter valid data but change phone\n3. Click Register","Phone: 987654321",
    "Error 'Phone number must be 10 digits' shown.","High")
def _(p):
    register(p, phone="987654321"); e = err(p,"phone")
    return f"Phone error: '{e}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC07","Registration","Phone number with exactly 10 digits (boundary)","Boundary Value Analysis / Positive","Positive",
    "BVA: the exact valid boundary must be accepted.",
    "1. Open register.html\n2. Enter valid data with 10-digit phone\n3. Click Register","Phone: 9876543210",
    "No phone error; registration succeeds.","High")
def _(p):
    register(p, phone="9876543210"); e = err(p,"phone"); m = msg(p)
    return f"Phone error: '{e or 'none'}'. Message: '{m}'.", e=="" and "successful" in m

@tc("TC08","Registration","Phone number with 11 digits (just above limit)","Boundary Value Analysis / Negative","Negative",
    "BVA: upper invalid boundary.",
    "1. Open register.html\n2. Enter valid data but change phone\n3. Click Register","Phone: 98765432101",
    "Error 'Phone number must be 10 digits' shown.","High")
def _(p):
    register(p, phone="98765432101"); e = err(p,"phone")
    return f"Phone error: '{e}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC09","Registration","Phone number containing letters","Equivalence Partitioning / Negative","Negative",
    "Invalid-character partition for phone field.",
    "1. Open register.html\n2. Enter valid data but change phone\n3. Click Register","Phone: 98765abcde",
    "Error shown; no account created.","Medium")
def _(p):
    register(p, phone="98765abcde"); e = err(p,"phone")
    return f"Phone error: '{e}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC10","Registration","Password with 7 characters (just below minimum)","Boundary Value Analysis / Negative","Negative",
    "BVA: lower invalid boundary of password length (min = 8).",
    "1. Open register.html\n2. Enter valid data but 7-char password in both password fields\n3. Click Register","Password: Abc@123 (7 chars)",
    "Error 'Password must be at least 8 characters' shown.","High")
def _(p):
    register(p, pwd="Abc@123"); e = err(p,"password")
    return f"Password error: '{e}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC11","Registration","Password with exactly 8 characters (boundary)","Boundary Value Analysis / Positive","Positive",
    "BVA: the minimum valid length must be accepted.",
    "1. Open register.html\n2. Enter valid data with 8-char password in both fields\n3. Click Register","Password: Abc@1234 (8 chars)",
    "No password error; registration succeeds.","High")
def _(p):
    register(p, pwd="Abc@1234"); e = err(p,"password"); m = msg(p)
    return f"Password error: '{e or 'none'}'. Message: '{m}'.", e=="" and "successful" in m

@tc("TC12","Registration","Confirm password does not match password","Validation / Negative","Negative",
    "Prevents users locking themselves out through a typing mistake.",
    "1. Open register.html\n2. Enter valid data, type a different confirm password\n3. Click Register","Password: Test@1234\nConfirm: Test@12345",
    "Error 'Passwords do not match' shown under Confirm Password.","High")
def _(p):
    register(p, conf="Test@12345"); e = err(p,"confirmPassword")
    return f"Confirm error: '{e}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC13","Registration","Register again with an email that already exists","Functional / Negative","Negative",
    "Duplicate accounts must not be allowed.",
    "1. Register rahul.sharma@example.com\n2. Open register.html again\n3. Register again with the same email","Email: rahul.sharma@example.com (twice)",
    "Message 'An account with this email already exists'; only 1 account stored.","High")
def _(p):
    seed(p); register(p); m = msg(p)
    return f"Message: '{m}'. Users stored: {len(users(p))}.", "already exists" in m and len(users(p))==1

@tc("TC14","Registration","Duplicate email typed in different letter case","Equivalence Partitioning / Negative","Negative",
    "Emails are not case-sensitive in real life: RAHUL@x.com and rahul@x.com are the same mailbox.",
    "1. Register rahul.sharma@example.com\n2. Register again using RAHUL.SHARMA@EXAMPLE.COM","Email: RAHUL.SHARMA@EXAMPLE.COM",
    "Message 'An account with this email already exists'; only 1 account stored.","Medium")
def _(p):
    seed(p); register(p, email="RAHUL.SHARMA@EXAMPLE.COM"); m = msg(p)
    return f"Message: '{m}'. Users stored: {len(users(p))}.", "already exists" in m and len(users(p))==1

@tc("TC15","Registration","Full name containing only spaces","Validation / Negative","Negative",
    "A blank-looking name is as bad as an empty name; tests whitespace handling.",
    "1. Open register.html\n2. Type 3 spaces in Full Name, other data valid\n3. Click Register","Name: '   ' (3 spaces)",
    "Error 'Full name is required' shown; no account created.","Medium")
def _(p):
    register(p, name="   "); e = err(p,"fullName"); m = msg(p)
    return f"Name error: '{e or 'none'}'. Message: '{m}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC16","Registration","Full name containing digits and symbols only","Equivalence Partitioning / Negative","Negative",
    "A person's name should contain letters; checks invalid-character partition of Name.",
    "1. Open register.html\n2. Enter '1234@@@' as Full Name, other data valid\n3. Click Register","Name: 1234@@@",
    "Error shown asking for a valid name; no account created.","Low")
def _(p):
    register(p, name="1234@@@"); e = err(p,"fullName"); m = msg(p)
    return f"Name error: '{e or 'none'}'. Message: '{m}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

@tc("TC17","Registration","Password made up of only spaces (8 spaces)","Validation / Negative","Negative",
    "Checks that a meaningless password is not accepted just because it meets the length rule.",
    "1. Open register.html\n2. Type 8 spaces in both password fields, other data valid\n3. Click Register","Password: 8 spaces",
    "Error shown; no account created.","Medium")
def _(p):
    register(p, pwd=" "*8); e = err(p,"password"); m = msg(p)
    return f"Password error: '{e or 'none'}'. Message: '{m}'. Users saved: {len(users(p))}.", bool(e) and users(p)==[]

# ------------------------------ LOGIN ------------------------------
@tc("TC18","Login","Login with valid email and password","Functional / Positive","Positive",
    "Happy path for the main feature of the app.",
    "1. Open index.html\n2. Enter registered email and password\n3. Click Login",f"Email: {EMAIL}\nPassword: {PWD}",
    "User is taken to dashboard.html.","High")
def _(p):
    seed(p); login(p, EMAIL, PWD); p.wait_for_url("**/dashboard.html", timeout=4000)
    return f"Redirected to {p.url.split('/')[-1]}.", p.url.endswith("dashboard.html")

@tc("TC19","Login","Login with both fields empty","Validation / Negative","Negative",
    "Required-field validation on login.",
    "1. Open index.html\n2. Leave both fields empty\n3. Click Login","Empty email, empty password",
    "'Email is required' and 'Password is required' shown; user stays on login page.","High")
def _(p):
    p.goto(BASE+"index.html"); p.click("#loginBtn"); e1, e2 = err(p,"email"), err(p,"password")
    return f"Email error: '{e1}'. Password error: '{e2}'. URL: {p.url.split('/')[-1]}.", bool(e1) and bool(e2) and p.url.endswith("index.html")

@tc("TC20","Login","Login with invalid email format","Validation / Negative","Negative",
    "Format validation on login.",
    "1. Open index.html\n2. Enter 'rahul.sharma' as email and any password\n3. Click Login","Email: rahul.sharma\nPassword: Test@1234",
    "Error 'Enter a valid email address' shown.","Medium")
def _(p):
    login(p, "rahul.sharma", PWD); e = err(p,"email")
    return f"Email error: '{e}'.", bool(e)

@tc("TC21","Login","Login with correct email but wrong password","Functional / Negative","Negative",
    "Wrong passwords must never let a user in.",
    "1. Open index.html\n2. Enter registered email with wrong password\n3. Click Login",f"Email: {EMAIL}\nPassword: Wrong@999",
    "Message 'Incorrect password'; user stays on login page.","High")
def _(p):
    seed(p); login(p, EMAIL, "Wrong@999"); m = msg(p)
    return f"Message: '{m}'. URL: {p.url.split('/')[-1]}.", m=="Incorrect password" and p.url.endswith("index.html")

@tc("TC22","Login","Login with an email that is not registered","Functional / Negative","Negative",
    "Unknown users must not be logged in.",
    "1. Open index.html\n2. Enter an unregistered email\n3. Click Login","Email: nobody@example.com\nPassword: Test@1234",
    "Error message shown; user stays on login page.","High")
def _(p):
    seed(p); login(p, "nobody@example.com", PWD); m = msg(p)
    return f"Message: '{m}'. URL: {p.url.split('/')[-1]}.", bool(m) and p.url.endswith("index.html")

@tc("TC23","Login","Login using the email in UPPER CASE","Equivalence Partitioning / Positive","Positive",
    "Users often type emails with a different case (phone auto-capitalisation); they should still log in.",
    "1. Register rahul.sharma@example.com\n2. On login page type RAHUL.SHARMA@EXAMPLE.COM with correct password",f"Email: RAHUL.SHARMA@EXAMPLE.COM\nPassword: {PWD}",
    "Login succeeds and dashboard opens.","Medium")
def _(p):
    seed(p); login(p, "RAHUL.SHARMA@EXAMPLE.COM", PWD); time.sleep(.6)
    return f"URL: {p.url.split('/')[-1]}. Message: '{msg(p)}'.", p.url.endswith("dashboard.html")

@tc("TC24","Login","Password field hides typed characters","UI Testing / Positive","Positive",
    "Security and usability: passwords must be masked.",
    "1. Open index.html and register.html\n2. Type into password fields\n3. Observe the characters","Password: Test@1234",
    "Characters are shown as dots on both pages.","Medium")
def _(p):
    p.goto(BASE+"index.html"); a = p.get_attribute("#password","type")
    p.goto(BASE+"register.html"); b = p.get_attribute("#password","type"); c = p.get_attribute("#confirmPassword","type")
    return f"Input type: login={a}, register password={b}, confirm={c}.", a==b==c=="password"

# ------------------------------ FORGOT PASSWORD ------------------------------
@tc("TC25","Forgot Password","Reset link for a registered email","Functional / Positive","Positive",
    "Checks the forgot-password feature works for real users.",
    "1. Open index.html and click 'Forgot password?'\n2. Enter registered email\n3. Click Send Reset Link",f"Email: {EMAIL}",
    "Success message says a reset link was sent.","Medium")
def _(p):
    seed(p); p.click("#forgotLink"); p.fill("#email", EMAIL); p.click("#resetBtn"); m = msg(p)
    return f"Page: {p.url.split('/')[-1]}. Message: '{m}'.", "reset link" in m

@tc("TC26","Forgot Password","Reset link with empty and invalid email","Validation / Negative","Negative",
    "Validation must also protect secondary pages.",
    "1. Open forgot.html\n2. Click Send Reset Link with empty email\n3. Enter 'abc' and click again","Email: (empty), then abc",
    "'Email is required' then 'Enter a valid email address'.","Medium")
def _(p):
    p.goto(BASE+"forgot.html"); p.click("#resetBtn"); e1 = err(p,"email")
    p.fill("#email","abc"); p.click("#resetBtn"); e2 = err(p,"email")
    return f"Empty -> '{e1}'. 'abc' -> '{e2}'.", e1=="Email is required" and "valid" in e2

# ------------------------------ DASHBOARD / SESSION ------------------------------
@tc("TC27","Dashboard","Dashboard shows correct welcome message and user details","Functional / Positive","Positive",
    "User should see their own data after login.",
    "1. Login with valid credentials\n2. Read welcome text, name, email, phone",f"Email: {EMAIL}",
    "Welcome message with the name; Name, Email and Phone match registration.","High")
def _(p):
    seed(p); login(p, EMAIL, PWD); p.wait_for_url("**/dashboard.html")
    w, n, e, ph = p.inner_text("#welcome"), p.inner_text("#dName"), p.inner_text("#dEmail"), p.inner_text("#dPhone")
    return f"Welcome='{w}', Name='{n}', Email='{e}', Phone='{ph}'.", w=="Welcome, Rahul Sharma!" and (n,e,ph)==(NAME,EMAIL,PHONE)

@tc("TC28","Dashboard","Logout button ends the session","Functional / Positive","Positive",
    "Logout must really end the session, not only change the page.",
    "1. Login\n2. Click Logout\n3. Try to open dashboard.html directly","Registered user",
    "User goes to login page; opening dashboard.html again redirects back to login.","High")
def _(p):
    seed(p); login(p, EMAIL, PWD); p.wait_for_url("**/dashboard.html"); p.click("#logoutBtn"); p.wait_for_url("**/index.html")
    a = p.url.split('/')[-1]; p.goto(BASE+"dashboard.html"); time.sleep(.5); b = p.url.split('/')[-1]
    return f"After Logout -> {a}. Opening dashboard.html -> {b}.", a=="index.html" and b=="index.html"

@tc("TC29","Dashboard","Open dashboard URL without logging in","Functional / Negative","Negative",
    "Access control: protected pages must not be visible to strangers.",
    "1. Open a fresh browser (no login)\n2. Type localhost:8080/dashboard.html","Not logged in",
    "Redirected to login page.","High")
def _(p):
    p.goto(BASE+"dashboard.html"); time.sleep(.5)
    return f"Final page: {p.url.split('/')[-1]}.", p.url.endswith("index.html")

# ------------------------------ UI / SECURITY ------------------------------
@tc("TC30","UI","Navigation links work on all pages","UI Testing / Positive","Positive",
    "Broken links make the app unusable.",
    "1. Login page: click Create account\n2. Register page: click Login\n3. Login page: click Forgot password?\n4. Forgot page: click Back to login","None",
    "Each link opens the correct page.","Medium")
def _(p):
    p.goto(BASE+"index.html"); p.click("#registerLink"); a = p.url.split('/')[-1]
    p.click("#loginLink"); b = p.url.split('/')[-1]; p.click("#forgotLink"); c = p.url.split('/')[-1]
    p.click("#backLink"); d = p.url.split('/')[-1]
    return f"Pages visited: {a}, {b}, {c}, {d}.", [a,b,c,d]==["register.html","index.html","forgot.html","index.html"]

@tc("TC31","UI","Layout on a small mobile screen (375 px wide)","UI Testing / Positive","Positive",
    "Many users open sites on phones; page must not need sideways scrolling.",
    "1. Open register.html\n2. Resize browser window to 375 px width (or use Chrome DevTools device mode)","Screen width 375 px",
    "Form fits the screen; no horizontal scrollbar; all fields visible.","Low")
def _(p):
    p.set_viewport_size({"width":375,"height":700}); p.goto(BASE+"register.html")
    sw, cw = p.evaluate("document.documentElement.scrollWidth"), p.evaluate("document.documentElement.clientWidth")
    return f"Page scroll width={sw}px, visible width={cw}px.", sw<=cw

@tc("TC32","Security","HTML tags typed in Full Name are not executed","Validation / Negative","Negative",
    "Basic XSS check: user input must be displayed as text, never run as code.",
    "1. Register with Full Name <b>Hacker</b>\n2. Login and open dashboard","Name: <b>Hacker</b>",
    "Dashboard shows the tags as plain text (no bold, no script execution).","High")
def _(p):
    seed(p, [dict(name="<b>Hacker</b>", email=EMAIL, phone=PHONE, password=PWD)]); login(p, EMAIL, PWD); p.wait_for_url("**/dashboard.html")
    bold = p.evaluate("document.querySelectorAll('#welcome b, #dName b').length"); t = p.inner_text("#welcome")
    return f"Welcome text: '{t}'. <b> elements created: {bold}.", bold==0 and "<b>" in t

@tc("TC33","Security","Password storage after registration","Security / Negative","Negative",
    "Passwords should never be stored as readable text. Checked via DevTools > Application > Local Storage.",
    "1. Register a user\n2. Press F12 > Application > Local Storage > localhost:8080\n3. Open the 'users' entry",f"Password: {PWD}",
    "Password is not visible in readable form (it should be hashed).","High")
def _(p):
    register(p); time.sleep(.3); u = users(p)
    stored = u[0]["password"] if u else ""
    return f"Stored password value: '{stored}'.", stored != PWD and stored != ""

@tc("TC34","UI","Very long name (300 characters) on dashboard layout","Boundary Value Analysis / UI","Negative",
    "Long input must not break the page layout.",
    "1. Register with a 300-character name without spaces\n2. Login and open dashboard","Name: 300 x letter 'A'",
    "Text stays inside the card (wraps or is cut neatly).","Low")
def _(p):
    long = "A"*300; seed(p, [dict(name=long, email=EMAIL, phone=PHONE, password=PWD)]); login(p, EMAIL, PWD); p.wait_for_url("**/dashboard.html")
    card_w = p.evaluate("document.querySelector('.card').getBoundingClientRect().width")
    txt_w = p.evaluate("document.getElementById('welcome').scrollWidth")
    sw, cw = p.evaluate("document.documentElement.scrollWidth"), p.evaluate("document.documentElement.clientWidth")
    return f"Card width={card_w:.0f}px, welcome text width={txt_w}px, page scroll width={sw}px vs visible {cw}px.", txt_w <= card_w and sw <= cw

# ------------------------------ RUNNER ------------------------------
if __name__ == "__main__":
    out = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox"])
        for t in T:
            ctx = br.new_context(viewport={"width":1280,"height":800}); p = ctx.new_page()
            try:
                actual, ok = t["fn"](p)
            except Exception as ex:
                actual, ok = f"Test script error: {type(ex).__name__}: {str(ex)[:150]}", False
            p.screenshot(path=f"screenshots/{t['id']}.png")
            ctx.close()
            r = {k: v for k, v in t.items() if k != "fn"}; r.update(actual=actual, status="Pass" if ok else "Fail"); out.append(r)
            print(f"{t['id']} {r['status']:4} | {t['scenario']}\n      {actual}")
        br.close()
    json.dump(out, open("results.json","w"), indent=2)
    print(f"\nTotal={len(out)} Pass={sum(r['status']=='Pass' for r in out)} Fail={sum(r['status']=='Fail' for r in out)}")
