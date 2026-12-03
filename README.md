# 1600 for All: SAT practice

A free, installable (PWA) SAT practice site for GitHub Pages. It has 1,076 original questions covering all 8 digital-SAT content domains, and every question has an explanation.

- **Reading & Writing (480):** Craft & Structure, Information & Ideas (including data tables), Standard English Conventions, Expression of Ideas
- **Math (596):** Algebra, Advanced Math, Problem-Solving & Data Analysis, Geometry & Trig. More than half (345) are type-in (student-produced response) questions, which is more than the real test (about 25%). Typing the answer is better practice than picking one.
- **Practice modes:** quick sets, a custom set builder (by domain, difficulty, unseen, missed or bookmarked), timed modules (R&W 27 questions in 32 min, Math 22 questions in 35 min), and review of past mistakes
- Move freely between questions in any set: back and skip buttons, plus an "All questions" grid. **Mark for review** flags a question, and a **Before you finish** screen lists marked, unanswered and unchecked questions
- **Save for later** keeps questions for future sessions, under "Saved for later" on the home screen. Students can also cross out answer choices and see results by domain
- **Report a problem** on any question. It opens an email to info+sat@icecubelabs.xyz with the question ID, text, answers and the student's answer already filled in. To find a reported question, run `grep -o '"id":"ID"' data/questions.json`, or search the `tools/` files for its text.
- Works offline and installs to a phone home screen. Progress stays in the browser's localStorage only.

## Deploy to GitHub Pages
```sh
git init && git add . && git commit -m "SAT practice site"
gh repo create 1600forall --public --source=. --push
gh api -X POST repos/{owner}/1600forall/pages -f "source[branch]=main" -f "source[path]=/"
```
(Or in the repo, go to **Settings → Pages → Deploy from branch → main / root**.) The site will be at `https://<user>.github.io/1600forall/`.

**Add to home screen:** on iPhone, open the site in Safari and tap **Share → Add to Home Screen**. On Android, open it in Chrome and tap **Install app**.

## Adding or changing questions
The questions live in `data/questions.json`, which `tools/build.py` generates. Don't edit that file by hand.

| File | Contents |
|---|---|
| `tools/math_gen.py` | Math templates with random values and worked explanations. To get more questions, raise the counts in `TEMPLATES` or `MATH_SCALE` in `build.py`. |
| `tools/math_written.py` | Hand-written statistics concept questions |
| `tools/rw_*.py` | Hand-written Reading & Writing questions (list the correct choice first; the build shuffles the choices) |

```sh
python3 tools/build.py        # regenerates data/questions.json (fixed seed; IDs come from each question's text, so they stay the same when you add questions)
```
After you deploy changes, bump `VERSION` in `sw.js` so installed phones fetch the new files.

Not affiliated with College Board. All passages are written for practice, and the people and studies in them may be fictional.
