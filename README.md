# nocap.page

The NO-CAP site and its default registry, in one repository.

NO-CAP is a voluntary standard. An author adds falsifiable predictions, each with a check date, to their own published work, and files them here so anyone can check them later. Each entry is one small JSON file in `entries/`.

## File an entry

Paste this into your AI agent:

> Read https://nocap.page/skill/SKILL.md and follow it to help me add NO-CAP predictions to my piece: [link or file path]

The agent drafts predictions from what the piece already says, agrees the wording with you, and gives you a short box to add to the piece. It then opens a pull request here. The steps are in [skill/SKILL.md](skill/SKILL.md).

## An entry

```json
{
  "nocap": "0.1",
  "id": "nc-8fbab5494ad0",
  "author": "Jane Doe",
  "work": {"title": "Where inflation goes next", "url": "https://example.com/where-inflation-goes-next"},
  "predictions": [
    {"prediction": "US CPI-U inflation, December 2027 over December 2026, is below 3%.",
     "check_date": "2028-01-15", "source": "BLS CPI-U, first release", "confidence": 0.7}
  ],
  "filed": "2026-12-21"
}
```

Each prediction has four fields, and `confidence` is optional. The `id` is the first 12 hex characters of the SHA-256 of `{"author", "predictions"}`, written as compact JSON with sorted keys. The author puts the id in the original piece. That shows the person who controls the piece filed exactly these predictions; changing any of them changes the id.

`python3 tools/nocap.py` creates ids, prints the box in plain text, HTML and Markdown, and checks entries. It uses only the Python standard library.

## Review

A pull request may only add `entries/nc-<id>.json`. The automated check validates the file, recomputes the id and looks for it on the author's page. A person then reads the entry and merges it by hand. Once merged, the site republishes and the entry appears at `https://nocap.page/registry/#<id>`.

Entries are not edited after merging. A correction is a new entry that says what it replaces.

## Checking

On or after a prediction's check date, anyone can check it against its stated source. Checks are not stored here yet.

## License

[MIT](LICENSE)
