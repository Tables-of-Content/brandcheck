# Publishing workflow

This is the path a public piece takes at Tables of Content, from draft to the site or a channel. The same gates apply to copy, layout and tools.

```mermaid
flowchart TD
  ownerNeed[Owner request or scheduled routine] --> route[Work is routed to the specialists who can help]
  route --> draft[Specialist draft]
  draft --> review[Parallel review]
  review --> ce[Copy Editor: voice and house rules]
  review --> pt[Product Truth: claims against what we actually offer]
  review --> gd[Graphic Designer: layout and art]
  review --> tqa[Tools QA: figures and tool behavior]
  review --> more[Other specialists as needed]
  ce --> cqa[Content QA: accuracy and completeness]
  pt --> cqa
  gd --> cqa
  tqa --> cqa
  more --> cqa
  cqa --> clear{Reviews clear?}
  clear -->|No, notes go back to the specialist who wrote it| draft
  clear -->|Yes, no go-ahead required| publish[Publish or send]
  clear -->|Yes, go-ahead required| go[Owner go-ahead on this exact piece, where required]
  go -->|Not given, or a later revision| draft
  go -->|Given| publish
```

A review is invited when that specialist can add value. A typography-only change may not need Tools QA. A change to a calculator or its figures always does.

For site pages, email, videos, tools, profile changes and filings, the owner go-ahead is a separate gate, and clearing review is not the same as permission to publish. Social posts go out once every review has cleared. A go-ahead does not transfer to a new file or a new revision of the same file.
