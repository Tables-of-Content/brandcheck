# Publishing workflow

This is the path a public piece takes at Tables of Content, from draft to the site or a channel. The same gates apply to copy, layout and tools.

```mermaid
flowchart TD
  ownerNeed[Owner request or scheduled routine] --> route[Work is routed to the specialists who can help]
  route --> draft[Specialist draft]
  draft --> review[Parallel review]
  review --> ce[Copy Editor: voice and house rules]
  review --> cqa[Content QA: accuracy and completeness]
  review --> gd[Graphic Designer: layout and art]
  review --> tqa[Tools QA: figures and tool behavior]
  review --> more[Other specialists as needed]
  ce --> clear{Reviews clear?}
  cqa --> clear
  gd --> clear
  tqa --> clear
  more --> clear
  clear -->|No, notes go back together| draft
  clear -->|Yes| go[Owner go-ahead on this exact piece]
  go -->|Not given, or a later revision| draft
  go -->|Given| publish[Publish or send]
```

A review is invited when that specialist can add value. A typography-only change may not need Tools QA. A numbers change always does.

The owner go-ahead is a separate gate. Clearing review is not the same as permission to publish. A go-ahead does not transfer to a new file or a new revision of the same file.
