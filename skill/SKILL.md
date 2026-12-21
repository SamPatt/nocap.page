---
name: nocap
description: Help an author add NO-CAP falsifiable predictions to a piece of their own writing, agree the exact wording with them, and file the approved entry to the NO-CAP registry. Use when someone asks to "add NO-CAP predictions", "file a NO-CAP entry" or pastes the nocap.page prompt.
---

# NO-CAP: file falsifiable predictions for a piece of writing

NO-CAP is a voluntary standard. An author adds a few falsifiable predictions, each with a date to check it, to work they have already published or are about to publish. The predictions go on a public ledger at https://nocap.page, where anyone can check them when the date arrives. A miss is as much good practice as a hit. The point is that the reasoning can be checked.

You are helping **the author**. They own every word that gets filed. Your job is to draft, ask, and do the paperwork.

## Rules

- Only draft predictions the piece already makes or clearly implies. Do not invent new claims or change the argument.
- Never guess a confidence number. If the piece says "likely", ask the author whether they want to give a number; if not, leave confidence out.
- Nothing is filed without the author's explicit approval of the final wording ("yes, file it" or similar).
- File only for the person you are talking to, about their own work. If they want to file for someone else's writing, stop: that is a third-party record, which this skill does not cover.
- Never put secrets, private data or unpublished text from others into the entry.

## Steps

### 1. Read the piece
Get the link or file from the author. Read the whole thing.

### 2. Draft one to three predictions
Look for statements about the future that could turn out true or false. For each, write:

- **prediction**: one sentence that a stranger could check without asking the author anything. Name the measure, the place, the period and the threshold. Good: "US CPI-U inflation, December 2027 over December 2026, is below 3%." Too vague: "Inflation will cool."
- **check_date**: when the answer will be known (YYYY-MM-DD), usually just after the data is released.
- **source**: where the answer will come from. Good: "BLS CPI-U, first release". Too vague: "official data".
- **confidence** (optional): a number between 0 and 1, only if the author gives one.

Prefer fewer, sharper predictions. If nothing in the piece can be made checkable, say so. That is a fine outcome.

### 3. Agree the wording with the author
Show each draft as a short card, then ask for changes:

```
Prediction 1
  Prediction:  US CPI-U inflation, December 2027 over December 2026, is below 3%.
  Check date:  2028-01-15
  Source:      BLS CPI-U, first release
  Confidence:  70%
```

Point out anything you had to decide, such as which index or which date. Keep going until the author approves each one or drops it. Also confirm:
- the author's name as it should appear
- the piece's title and its public https link (if it is not published yet, the link it will have)

### 4. Make the entry
Write `entry.json`:

```json
{
  "author": "Jane Doe",
  "work": {"title": "Where inflation goes next", "url": "https://example.com/where-inflation-goes-next"},
  "predictions": [
    {"prediction": "US CPI-U inflation, December 2027 over December 2026, is below 3%.",
     "check_date": "2028-01-15", "source": "BLS CPI-U, first release", "confidence": 0.7}
  ]
}
```

Then fill in the id and get the box:

```
curl -sO https://nocap.page/tools/nocap.py
python3 nocap.py new entry.json
```

This adds `"nocap": "0.1"`, today's `"filed"` date and the `"id"`. The id is a hash of the author's name and the predictions, so the box in the post proves exactly these predictions were filed by whoever controls the post. If you cannot run Python, compute the id like this: SHA-256 of the UTF-8 JSON `{"author":…,"predictions":[…]}` with sorted keys and no spaces, take the first 12 hex characters, and prefix `nc-`.

### 5. The author adds the box to the piece
The tool prints three versions. Give the author the one that suits their platform:
- **Plain text**: works anywhere, including Substack, Medium and social posts.
- **HTML**: for sites that accept HTML.
- **Markdown**: for blogs and GitHub.

The id (`nc-…`) must appear on the page; the reviewer checks for it. The author can put the box at the end of the piece. Wait until they say it is live.

### 6. File the entry
Rename the file to `<id>.json` (for example `nc-3f9a2c7b1e04.json`) and propose it to the registry at https://github.com/SamPatt/nocap.page, in the `entries/` folder.

With the GitHub CLI (`gh`) signed in as the author:
```
gh repo fork SamPatt/nocap.page --clone && cd nocap.page
cp ../nc-XXXXXXXXXXXX.json entries/
python3 tools/nocap.py check entries/nc-XXXXXXXXXXXX.json
git add entries && git commit -m "Add NO-CAP entry nc-XXXXXXXXXXXX"
git push && gh pr create --fill
```

Without `gh`: have the author open
`https://github.com/SamPatt/nocap.page/new/main/entries?filename=<id>.json`
and paste the JSON. GitHub will offer to open a pull request for them.

### 7. Tell the author what happens next
A person reviews each new entry. Once it is merged, it appears at `https://nocap.page/#<id>`. On each check date, anyone (or anyone's AI) can check the prediction against its source. Held or missed, it stays on the record.
