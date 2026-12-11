# Run GapSense on a Mac (Apple silicon), step by step

This takes about 20 minutes the first time, mostly downloads. After that, starting the demo is one command.
Everything runs offline on the laptop once it is installed.

## 1. Open Terminal

Press Cmd+Space, type `Terminal`, press Enter. Every command below is typed (or pasted) there, then Enter.

## 2. Install Homebrew (skip if `brew --version` already works)

```bash
brew --version
```

If that says "command not found", install Homebrew. It also installs Apple's command line tools, which include git.

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

At the end it prints two "Next steps" commands that add `brew` to your PATH. Run them, or run these (same thing on Apple silicon):

```bash
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
```

```bash
eval "$(/opt/homebrew/bin/brew shellenv)"
```

## 3. Install Python 3.12 and Node.js 22

The backend needs Python 3.11 or newer (3.12 is the tested one). The frontend (Vite 8) needs Node 20.19+ or 22.12+.

```bash
brew install python@3.12 node@22 git
```

```bash
echo 'export PATH="/opt/homebrew/opt/node@22/bin:$PATH"' >> ~/.zprofile
```

```bash
source ~/.zprofile
```

Check the versions:

```bash
python3.12 --version
```

```bash
node --version
```

You want `Python 3.12.x` and `v22.x`.

## 4. Get the code

A fresh copy in your home folder is the safest choice, because main's history was cleaned up on 11 Dec 2026.

```bash
cd ~
```

```bash
git clone https://github.com/jitheender-ops/gapsense-cnl-ps1.git gapsense
```

```bash
cd ~/gapsense
```

If you already have a copy and want to update it instead, first make sure `git status` shows nothing you want to keep, then:

```bash
git fetch origin && git checkout main && git reset --hard origin/main
```

## 5. Add the real-data evidence (one time, optional but recommended)

Without this, the Evidence screen shows only the synthetic test. With it, judges also see the backtest on real sales data.

1. Open https://archive.ics.uci.edu/dataset/502/online+retail+ii in your browser and press Download.
2. Unzip the download (double-click it in Finder). You get `online_retail_II.xlsx`.
3. Leave it in Downloads, or move it into the project:

```bash
mkdir -p ~/gapsense/"4 Prototype"/backend/data/uci
```

```bash
mv ~/Downloads/online_retail_II.xlsx ~/gapsense/"4 Prototype"/backend/data/uci/
```

The start script finds it in either place and builds `backend/data/eval_uci.json` the first time (a few minutes). It keeps that file across rebuilds.

## 6. Start the demo

```bash
cd ~/gapsense/"4 Prototype"
```

```bash
./run_demo.sh --fresh
```

The first run creates the Python environment, installs the Python and npm packages, builds the demo world (about 20 seconds) and, if the UCI file is there, runs the real-data backtest. Then it opens the browser.

When you see `GapSense is running: http://localhost:5179`, open http://localhost:5179 if the browser didn't open by itself. Click a demo account to sign in (no password).

## 7. Stop and restart

Stop both servers: press Ctrl+C in the Terminal window that runs the demo.

Restart with the same data:

```bash
./run_demo.sh
```

Restart from the start of the demo story (clock back to 8 Dec 2026, every card new). Do this before each panel:

```bash
./run_demo.sh --fresh
```

## 8. Check everything passes (optional)

```bash
cd ~/gapsense/"4 Prototype"/backend && .venv/bin/python -m pytest -q
```

You should see `246 passed`.

```bash
cd ~/gapsense/"4 Prototype"/frontend && npm test
```

You should see `pass 12` and `fail 0`.

## If something goes wrong

**"Permission denied" when running `./run_demo.sh`**

```bash
chmod +x ~/gapsense/"4 Prototype"/run_demo.sh
```

**"Port 8765 is already in use" or "Port 5179 is already in use"** (an old demo is still running)

```bash
kill $(lsof -ti tcp:8765) $(lsof -ti tcp:5179)
```

Then start again.

**"Python 3.11 or newer is needed", or the Python packages fail to install**

Check `python3.12 --version` works (step 3). Then delete the half-made environment and start again:

```bash
rm -rf ~/gapsense/"4 Prototype"/backend/.venv
```

```bash
cd ~/gapsense/"4 Prototype" && ./run_demo.sh --fresh
```

**npm errors, or "Vite requires Node.js version 20.19+ or 22.12+"**

Check `node --version` shows v22 (step 3). Then reinstall the frontend packages:

```bash
rm -rf ~/gapsense/"4 Prototype"/frontend/node_modules
```

```bash
cd ~/gapsense/"4 Prototype" && ./run_demo.sh --fresh
```

**Evidence says the real-data backtest isn't loaded**

`backend/data/eval_uci.json` is missing. Do step 5, then run `./run_demo.sh` again. To build it by hand:

```bash
cd ~/gapsense/"4 Prototype"/backend && .venv/bin/python -m scripts.backtest_uci data/uci/online_retail_II.xlsx
```

**"The backend did not start"**

Read the lines just above that message for the Python error. The usual causes are a half-installed environment (delete `.venv` as above) or a damaged demo database:

```bash
rm -f ~/gapsense/"4 Prototype"/backend/data/gapsense.db
```

```bash
cd ~/gapsense/"4 Prototype" && ./run_demo.sh --fresh
```

**The page is blank or shows an old screen**

Hard-refresh the browser with Cmd+Shift+R.

## During the panel

- Follow `4 Prototype/JUDGE_WALKTHROUGH.md` in order. Show Today before pressing Advance time, because the list changes once the clock moves.
- Leave **Run engines** alone unless asked: it rebuilds every card.
- Keep the Mac plugged in, and turn off sleep while presenting (System Settings, Lock Screen).
