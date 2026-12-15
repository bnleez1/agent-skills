# Substack Tagging Taxonomy & Governance Reference

Companion reference for the `substack-tagging` skill.

---

## 1. How Substack Tags Actually Work

**Core mental model:**
- **Sections** = separate magazines (readers subscribe/mute them individually; a post belongs to only one Section).
- **Publication Categories** = bookstore shelves (Substack's global directory, set once at publication level).
- **Tags** = the *index at the back of your book*—helping a reader who loved one essay immediately binge every related piece at `/t/<tag-slug>`.

| Substack Feature | What It Does | Discovery & SEO Impact | How to Use It Here |
| :--- | :--- | :--- | :--- |
| **Tags** (`/t/tag-slug`) | Micro-level topic metadata. Generates automatic archive pages, powers homepage tag blocks, and can be linked in the nav bar. | **High internal UX** (keeps readers exploring). *Modest* external SEO (auto-generated pages are thin). | Primary organizational tool. Maintain a disciplined set of **12–16 canonical tags**. |
| **Sections** | Macro-level sub-publications with separate email opt-ins. One section max per post. | Structures the homepage and lets readers subscribe/mute specific streams. | Keep all written essays in the main publication stream for now. Add a Section only if a distinct format (e.g., Podcast) needs its own opt-in. |
| **Publication Categories** | Global Substack directory labels (e.g., *Education*) set at the publication level, not per post. | Drives Substack app recommendations, leaderboards, and global discovery. | Set once in Publication Settings. Do not confuse with post-level tags. |
| **SEO Title, Meta & Slug** | Custom search snippet and post URL set in `Post Settings → SEO Options`. | **Primary external SEO lever** for Google search traffic. | Optimize here for search keywords (e.g., *"pedagogical judgment AI English teaching"*) rather than stuffing tags. |

---

## 2. Worked Examples

### Example 1: Flagship Essay
- **Title:** *"Beyond the Prompt List: Why Pedagogical Judgment Matters More Than AI Tricks"*
- **Recommended Tags (4):** `Behind the Syllabus`, `NDAA: Decide`, `Pedagogical Judgment`, `Novice Teachers`
- **Why it works:** Anchors the essay in the curriculum/instructional-decision pillar, maps the core argument directly to *Decide*, and places it in flagship `Pedagogical Judgment` and `Novice Teachers` hubs.
- **Skipped:** `AI Prompts`, `ChatGPT`, `AI Tools` (attract tool-hunters rather than educators seeking pedagogical depth).
- **Possible swap:** If the draft strongly emphasizes academic writing and assessment, swap `Novice Teachers` for `Assessment Redesign` or `Academic Writing`.

### Example 2: Anonymized Classroom Evidence
- **Title:** *"What My Writing I Students Actually Did When I Allowed AI on Draft 1"*
- **Recommended Tags (4):** `Student Voice & AI`, `NDAA: Notice`, `Academic Writing`, `AI Transparency`
- **Why it works:** Captures classroom observation (`Student Voice & AI` + `NDAA: Notice`) and connects directly to writing pedagogy and transparent documentation practices. Builds an anonymized case-study archive.

### Example 3: Practical Decision Aid / Heuristic
- **Title:** *"The 3-Question Delegation Test: Should You Let AI Do This Lesson-Planning Task?"*
- **Recommended Tags (4):** `Behind the Syllabus`, `NDAA: Decide`, `AI Delegation`, `Heuristics`
- **Why it works:** Adds `Heuristics` so readers find all decision aids at `/t/heuristics`—and makes it easy to track which tools earn the highest engagement for future lead magnets or paid toolkits.

### Example 4: Minimal 3-Tag Field Note
- **Title:** *"Why a Rubric That Only Grades Final Essays Fails in an AI Classroom"*
- **Recommended Tags (3):** `Field Notes`, `NDAA: Assess`, `Assessment Redesign`
- **Why it works:** Clean, minimal 3-tag set. Avoids redundant micro-tags like `Rubrics` or `Grading`—both belong under `Assessment Redesign` until there are 10+ posts on rubrics alone.

### Example 5: Research Synthesis
- **Title:** *"What Recent EFL Research Reveals About Cognitive Offloading in L2 Writing"*
- **Recommended Tags (4):** `Student Voice & AI`, `NDAA: Notice`, `Academic Writing`, `Research Briefs`
- **Why it works:** Connects a recurring research roundup to `/t/research-briefs`, reinforcing positioning as a practicing university researcher and teacher educator.

### Example 6: Podcast Episode (Main Stream)
- **Title:** *"Episode 4: Grading Process Over Product in First-Year EFL Writing"*
- **Recommended Tags (4):** `Behind the Syllabus`, `NDAA: Assess`, `Assessment Redesign`, `Podcast`
- **Why it works:** Keeps total tags at 4 by pairing 1 Pillar + 1 NDAA Stage + 1 Core Topic + the `Podcast` format tag. (If podcasts are later moved into a dedicated Substack Section, drop `Podcast` and optionally add `Academic Writing`.)

---

## 3. Turning Tags Into Ecosystem Assets

| Ecosystem Touchpoint | How to Leverage Tag Hubs (`/t/...`) |
| :--- | :--- |
| **Welcome Email & "Start Here" Page** | Once a tag has 3+ strong posts, link directly to its URL (e.g., *"New to teaching with AI? Start with my essays on Pedagogical Judgment → `/t/pedagogical-judgment`"*). |
| **Homepage Layout Blocks** | In Substack's Website Theme Editor, add horizontal or grid blocks filtered by the 3 Pillar tags (`Behind the Syllabus`, `Student Voice & AI`, `Field Notes`) or `Heuristics` so first-time visitors immediately see range. |
| **Top Navigation Bar** | Limit the top bar to **3–5 high-value items** (e.g., *About*, *Behind the Syllabus*, *Field Notes*, *Heuristics*, or a single *Topics* index page)—never all 16 tags. |
| **Obsidian & Quartz Sync** | Record exact canonical tags in `substack_tags:` YAML frontmatter in the article template and sync the published tags to the corresponding Obsidian or Quartz copy. |
| **Lead Magnets & Paid Products** | Track which tag hubs generate the most clicks, replies, and LinkedIn discussions. A high-demand tag (e.g., `Assessment Redesign` or `Heuristics`) signals what to package first into a downloadable guide or paid toolkit. |
| **Eventual Book Architecture** | Prefixing Layer 2 with `NDAA: ` groups all four dimensions in Substack's dropdown and turns `/t/ndaa-*` into curated chapter dossiers for Parts I–IV of a future manuscript. |

---

## 4. Quarterly Maintenance Audit (10 Minutes / Quarter)

When asked to audit an existing Substack tag list, guide the user through:

1. Open **Substack Dashboard → Settings → Tags**.
2. **Merge duplicates** (e.g., casing variants, singular/plural pairs, synonym creep).
3. **Review thin tags**: Flag any tag with only 1 post after 90 days—either merge it into a canonical parent tag or delete it.
4. **Promote mature hubs**: Any canonical tag with **5+ posts** is a candidate for the Welcome Email, "Start Here" resource list, or a Homepage Layout Block.
5. **Check taxonomy ceiling**: Confirm total active canonical tags stay within **12–16**.
