# ⚠️ FIX: flask_cors Not Installed

## Problem
Error: `Import "flask_cors" could not be resolved from source`

This means the `flask-cors` package is not installed.

---

## ✅ Quick Fix (30 seconds)

Open PowerShell in your project folder:

```powershell
cd "C:\Users\R K Lavakumar\OneDrive\FUTURE_FS_03\fake-news-detector"
```

Install all dependencies:

```powershell
pip install -r requirements.txt
```

**Expected output:**
```
Successfully installed pandas, numpy, scikit-learn, nltk, pymongo, flask, flask-cors, joblib
```

---

## Alternative: Install Individually

If above doesn't work, install directly:

```powershell
pip install flask-cors
```

---

## Verify Installation

Check if installed:

```powershell
pip list | findstr flask
```

You should see:
```
flask                2.3.2
flask-cors           4.0.0
```

---

## Try Again

After installation, run Flask API:

```powershell
python app.py
```

Should now see:
```
 * Running on http://localhost:5000
 * Debug mode: on
```

✅ **Problem solved!**

---

## If Still Getting Error

The error in VS Code is just a warning. The code will still work once you:

1. ✅ Install flask-cors: `pip install flask-cors`
2. ✅ Restart VS Code: `Ctrl + Shift + P` → "Python: Restart Language Server"
3. ✅ Run Flask: `python app.py`

Everything will work fine! 🎉
