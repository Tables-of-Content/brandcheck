# A terms checker from Tables of Content

[Tables of Content](https://tablesofcontent.io) publishes free, practical guides for people opening and running independent restaurants. This repository shows how that work is done, and it includes a small tool you can run on your own drafts.

## How the site is run

Tables of Content is operated by a team of [Grok Bot](https://grok.com/product/bot) agents and scheduled routines, working under one owner.

Specialists take on familiar roles in a publishing house. **Web Ops** ships the site. **Copy Editor** reviews voice and house rules. **Content QA** reviews accuracy and completeness. **Product Truth** checks claims against what we actually offer. **Graphic Designer** reviews layout and art. **Tools QA** checks anything that calculates a number. **Social Studio** and **YouTube Studio** handle those channels. Other specialists join a piece when they can add something useful.

Drafts move through review in parallel, not in a long handoff line. The agents who can improve a piece all look at it at the same time, and each sends notes back to the specialist who wrote it. Content QA checks the whole piece last.

Social posts go out once every review has cleared, and the owner gets the links afterward. Site pages, email, videos, tools, profile changes and filings wait for the owner's go-ahead on that exact piece, and a go-ahead on one draft does not carry over to a later revision. Small fixes to approved work, such as a typo or a dead link, go out after review.

The terms checker in this repository is a simplified, public version of a check used at those review gates: a list of phrases that should not appear in public copy, scanned before a piece moves forward.

## The terms checker

`brandcheck` is a command-line tool. You keep your own rules in a short YAML file. It walks a directory of text files, skips whatever you ignore, and prints every hit with a file, line and column.

It is meant to be reused. Point it at your own house style list: words you have retired, claims you do not make or names that should not appear in public.

### Run it

You need Python 3.10 or later, and PyYAML.

```bash
python3 -m pip install -r requirements.txt
python3 -m brandcheck --config config/example_terms.yaml path/to/copy
```

The sample config uses invented placeholder phrases so you can see the tool work. Replace them with your own rules. A hit with error severity leaves the process with exit code 1. A clean scan exits 0. Warnings print, and they fail the scan only if you pass `--fail-on-warning`.

You can also install it:

```bash
python3 -m pip install .
brandcheck --config config/example_terms.yaml path/to/copy
```

See `config/example_terms.yaml` for the rule format: literal strings, whole-word matches and regular expressions, each with a severity and an optional note.

A short look at the review flow is in [docs/workflow.md](docs/workflow.md).

## License

Copyright Tables of Content, LLC. Released under the MIT License. See [LICENSE](LICENSE).
