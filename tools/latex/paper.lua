-- Pandoc Lua filter for converting Markdown papers
-- into clean, publication-grade LaTeX.

local stringify = pandoc.utils.stringify

local FORMAL_STATEMENT_PATTERNS = {
  "^Definition%s+%d+",
  "^Proposition%s+%d+",
  "^Theorem%s+%d+",
  "^Theorem%s*%(",
  "^Lemma%s+%d+",
  "^Corollary%s+%d+",
  "^Principle%s+%d+",
}

local FIGURE_GRAPHICS_OPTS = "width=0.86\\textwidth,height=0.38\\textheight,keepaspectratio"

-- Normalize POSIX relative path segments (handles ../ and ./)
local function normpath(base_dir, rel_path)
  local combined = (base_dir == "" or base_dir == ".") and rel_path or (base_dir .. "/" .. rel_path)
  local parts = {}
  for part in combined:gmatch("[^/]+") do
    if part == ".." then
      if #parts > 0 then
        table.remove(parts)
      end
    elseif part ~= "." and part ~= "" then
      table.insert(parts, part)
    end
  end
  return table.concat(parts, "/")
end

local function is_space(el)
  return el.t == "Space" or el.t == "SoftBreak"
end

-- Return the inner inlines if blk is a paragraph consisting of a single Emph.
local function get_emph_para_content(blk)
  if blk and blk.t == "Para" and #blk.content == 1 and blk.content[1].t == "Emph" then
    return blk.content[1].content
  end
  return nil
end

-- Return the image src if blk is a standalone image Para or Figure, else nil.
local function get_standalone_image_src(blk)
  if blk.t == "Para" and #blk.content == 1 and blk.content[1].t == "Image" then
    return blk.content[1].src
  end
  if blk.t == "Figure" then
    local src = nil
    pandoc.walk_block(blk, {
      Image = function(im)
        src = im.src
      end,
    })
    return src
  end
  return nil
end

-- The newer papers italicize the whole caption and supply the figure number,
-- including appendix prefixes. Older papers italicize just "Figure N."
local function extract_figure_caption(blk)
  if not blk or blk.t ~= "Para" or #blk.content == 0 or blk.content[1].t ~= "Emph" then
    return nil
  end
  local label = stringify(blk.content[1])
  if #blk.content == 1 and label:match("^Figure%s+%u?%d+:") then
    return blk.content[1].content, true
  end
  if not label:match("^Figure%s+%d+%.?$") then
    return nil
  end
  local start_idx = (blk.content[2] and blk.content[2].t == "Space") and 3 or 2
  local caption = {}
  for idx = start_idx, #blk.content do
    table.insert(caption, blk.content[idx])
  end
  return caption
end

-- Check if a BulletList is an Axiom block (all items start with **Axiom N...**).
local function is_axiom_list(blk)
  if blk.t ~= "BulletList" or #blk.content == 0 then
    return false
  end
  for _, item in ipairs(blk.content) do
    local first_blk = item[1]
    if not first_blk or (first_blk.t ~= "Para" and first_blk.t ~= "Plain") then
      return false
    end
    local lead_inline = first_blk.content[1]
    if not lead_inline or lead_inline.t ~= "Strong" then
      return false
    end
    if not stringify(lead_inline):match("^Axiom%s+%d+") then
      return false
    end
  end
  return true
end

-- Check if a Para begins a formal statement (Definition/Proposition/Theorem/Lemma/Corollary/Principle).
local function is_formal_statement_start(blk)
  if blk.t ~= "Para" or #blk.content == 0 or blk.content[1].t ~= "Strong" then
    return false
  end
  local lead = stringify(blk.content[1])
  for _, pattern in ipairs(FORMAL_STATEMENT_PATTERNS) do
    if lead:match(pattern) then
      return true
    end
  end
  return false
end

-- Check if a block is a display-math-only paragraph.
local function is_display_math_para(blk)
  return blk.t == "Para"
    and #blk.content == 1
    and blk.content[1].t == "Math"
    and blk.content[1].mathtype == "DisplayMath"
end

-- Check if a Para is a brief parenthetical remark directly following a formal statement.
local function is_parenthetical_remark(blk)
  if blk.t ~= "Para" or #blk.content == 0 then
    return false
  end
  local txt = stringify(blk)
  return txt:match("^%(") ~= nil and #txt < 180
end

-- Convert Pandoc inlines to a trimmed raw LaTeX string.
local function inlines_to_latex(inlines)
  local rendered = pandoc.write(pandoc.Pandoc({ pandoc.Plain(inlines) }), "latex")
  return rendered:gsub("%s+$", "")
end

-- Check if a Link points to a Lean file (before URL rewrite).
local function is_lean_link(el)
  return el.t == "Link"
    and el.target ~= nil
    and (el.target:match("%.lean") ~= nil or el.target:match("lean/") ~= nil)
end

-- Check whether the inline immediately before a Lean link indicates a standalone citation.
local function precedes_standalone_lean(prev)
  if not prev then
    return true
  end
  if prev.t == "Math" then
    return prev.text:match("\\blacksquare%s*$") ~= nil
  end
  if prev.t == "Str" or prev.t == "Emph" or prev.t == "Strong" then
    -- Ends with sentence punctuation or closing paren/bracket (but NOT opening paren).
    return stringify(prev):match("[%.%?!:%]%)]$") ~= nil
  end
  return false
end

local function last_non_space(inlines)
  for idx = #inlines, 1, -1 do
    if not is_space(inlines[idx]) then
      return inlines[idx]
    end
  end
  return nil
end

-- Rewrite relative links into full GitHub URLs and normalize GitHub-style anchors.
local function rewrite_link(el, ctx)
  local target = el.target
  if not target or target == "" or target:match("^https?://") or target:match("^mailto:") then
    return el
  end
  if target:match("^#") then
    local frag = target:sub(2)
    local id = ctx.header_ids[frag] or ctx.header_ids[frag:gsub("^%d+%-", "")]
    if id then
      el.target = "#" .. id
      -- Keep frequent cross-references in running text unobtrusive.
      local label = stringify(el.content)
      if ctx.has_parts and (label:match("^Section ") or label:match("^Part ") or label:match("^Appendix ")) then
        el.content:insert(1, pandoc.RawInline("latex", "\\color{black}"))
      end
    end
    return el
  end
  if ctx.repo_url ~= "" then
    local path_part, anchor = target:match("^([^#]+)(#.*)$")
    if not path_part then
      path_part, anchor = target, ""
    end
    local norm = normpath(ctx.paper_rel_dir, path_part)
    -- Directories link to /tree/main/, files to /blob/main/
    local base = path_part:sub(-1) == "/" and ctx.repo_url:gsub("/blob/", "/tree/") or ctx.repo_url
    el.target = base .. "/" .. norm .. anchor
  end
  return el
end

-- Absorb a middot-separated cluster of Lean links starting at start_idx.
local function collect_lean_cluster(inlines, start_idx, ctx)
  local cluster = { rewrite_link(inlines[start_idx], ctx) }
  local j = start_idx + 1
  while j + 3 <= #inlines
    and is_space(inlines[j])
    and inlines[j + 1].t == "Str" and inlines[j + 1].text == "·"
    and is_space(inlines[j + 2])
    and is_lean_link(inlines[j + 3])
  do
    table.insert(cluster, pandoc.Space())
    table.insert(cluster, pandoc.Str("·"))
    table.insert(cluster, pandoc.Space())
    table.insert(cluster, rewrite_link(inlines[j + 3], ctx))
    j = j + 4
  end
  return cluster, j
end

local UNICODE_MATH_ARROWS = {
  { "→", "\\to" },
  { "↔", "\\leftrightarrow" },
  { "⇒", "\\Rightarrow" },
  { "⇔", "\\Leftrightarrow" },
}

local function has_unicode_arrow(text)
  for _, pair in ipairs(UNICODE_MATH_ARROWS) do
    if text:find(pair[1], 1, true) then
      return true
    end
  end
  return false
end

-- Split a Str containing bare Unicode arrows into Str + InlineMath so text
-- fonts without arrow glyphs (e.g. STIX Two Text) delegate cleanly to math font.
local function expand_unicode_arrows(text)
  local parts = { pandoc.Str(text) }
  for _, pair in ipairs(UNICODE_MATH_ARROWS) do
    local sym, tex = pair[1], pair[2]
    local next_parts = {}
    for _, node in ipairs(parts) do
      if node.t == "Str" and node.text:find(sym, 1, true) then
        local pos = 1
        while true do
          local s, e = node.text:find(sym, pos, true)
          if not s then
            if pos <= #node.text then
              table.insert(next_parts, pandoc.Str(node.text:sub(pos)))
            end
            break
          end
          if s > pos then
            table.insert(next_parts, pandoc.Str(node.text:sub(pos, s - 1)))
          end
          table.insert(next_parts, pandoc.Math("InlineMath", tex))
          pos = e + 1
        end
      else
        table.insert(next_parts, node)
      end
    end
    parts = next_parts
  end
  return parts
end

-- Walk an inline list: auto-link bare https:// URLs, bracket standalone Lean citations, rewrite relative links.
local function process_inlines(inlines, ctx)
  local out = {}
  local i = 1
  while i <= #inlines do
    local el = inlines[i]

    -- Auto-wrap bare URLs (e.g., https://doi.org/...) in \url{...} so xurl breaks cleanly.
    if el.t == "Str" and el.text:match("^https?://") then
      local url, trail = el.text:match("^(https?://[^%),;]+)(.*)$")
      if url then
        table.insert(out, pandoc.RawInline("latex", "\\url{" .. url .. "}"))
        if trail and trail ~= "" then
          table.insert(out, pandoc.Str(trail))
        end
      else
        table.insert(out, el)
      end
      i = i + 1

    -- Map bare Unicode arrows in prose to inline math so they render via the math font.
    elseif el.t == "Str" and has_unicode_arrow(el.text) then
      for _, node in ipairs(expand_unicode_arrows(el.text)) do
        table.insert(out, node)
      end
      i = i + 1

    -- Detect standalone Lean proof citations (single or middot-separated cluster).
    elseif is_lean_link(el) and precedes_standalone_lean(last_non_space(out)) then
      local cluster, next_idx = collect_lean_cluster(inlines, i, ctx)
      table.insert(out, pandoc.RawInline("latex", "\\leancite{" .. inlines_to_latex(cluster) .. "}"))
      i = next_idx

    elseif el.t == "RawInline" and el.format == "html" and el.text:match('^<a id="ref%-') then
      -- Pandoc drops raw HTML in LaTeX, including bibliography destinations.
      local id = el.text:match('^<a id="(ref%-[%w%-]+)">$')
      if id then
        table.insert(out, pandoc.RawInline("latex", "\\phantomsection\\label{" .. id .. "}"))
      end
      i = i + 1

    elseif el.t == "Link" then
      table.insert(out, rewrite_link(el, ctx))
      i = i + 1

    else
      table.insert(out, el)
      i = i + 1
    end
  end
  return out
end

local function walk_links(blk, ctx)
  return pandoc.walk_block(blk, {
    Inlines = function(inlines)
      return process_inlines(inlines, ctx)
    end,
  })
end

-- Rewrite SVG image path to converted vector PDF path.
local function svg_to_pdf_path(src, ctx)
  local basename = src:match("([^/]+)%.svg$")
  if basename then
    return ctx.fig_subdir .. "/" .. basename .. ".pdf"
  end
  return src
end

-- Strip manual numbering prefix from numbered headings so LaTeX numbers cleanly.
local function process_header(hdr, in_part)
  if hdr.level >= 2 and hdr.level <= 4 then
    local first = hdr.content[1]
    -- Subsections under unnumbered Parts use one continuous manual sequence.
    if not in_part and first and first.t == "Str" and first.text:match("^%d+[%.%d]*%.?$") then
      table.remove(hdr.content, 1)
      if hdr.content[1] and hdr.content[1].t == "Space" then
        table.remove(hdr.content, 1)
      end
    else
      -- Unnumbered heading (e.g., References, Open Questions)
      hdr.classes:insert("unnumbered")
    end
    -- Shift Markdown H2 -> LaTeX \section (level 1), H3 -> \subsection (level 2), etc.
    hdr.level = hdr.level - 1
  end
  return hdr
end

local function build_context(doc)
  -- Collect all Pandoc header identifiers so GitHub-style numbered anchors
  -- (e.g., #41-geometric-schedules-...) map cleanly to Pandoc's \label{...}.
  local header_ids = {}
  local has_parts = false
  for _, blk in ipairs(doc.blocks) do
    if blk.t == "Header" and blk.identifier and blk.identifier ~= "" then
      local id = blk.identifier
      header_ids[id] = id
      -- GitHub removes the period in "Part III." and "A.1"; Pandoc keeps it.
      local alias = id:gsub("%.", "")
      header_ids[alias] = header_ids[alias] or id
      if id:match("^part%-") then has_parts = true end
    end
  end
  return {
    repo_url = doc.meta["repo-url"] and stringify(doc.meta["repo-url"]) or "",
    paper_rel_dir = doc.meta["paper-rel-dir"] and stringify(doc.meta["paper-rel-dir"]) or "",
    fig_subdir = doc.meta["fig-subdir"] and stringify(doc.meta["fig-subdir"]) or "figures/pdf",
    header_ids = header_ids,
    has_parts = has_parts,
  }
end

-- Extract leading H1 (title/subtitle), italic author/date lines, and ## Abstract into doc.meta.
local function extract_front_matter(doc, ctx)
  local blocks = doc.blocks
  local i = 1

  if blocks[i] and blocks[i].t == "Header" and blocks[i].level == 1 then
    local title_str = stringify(blocks[i].content)
    local main_t, sub_t = title_str:match("^(.-):%s+(.+)$")
    if main_t and sub_t then
      doc.meta.title = pandoc.MetaInlines({ pandoc.Str(main_t) })
      doc.meta.subtitle = pandoc.MetaInlines({ pandoc.Str(sub_t) })
      doc.meta.shorttitle = pandoc.MetaInlines({ pandoc.Str(main_t) })
    else
      doc.meta.title = pandoc.MetaInlines(blocks[i].content)
      doc.meta.shorttitle = pandoc.MetaInlines(blocks[i].content)
    end
    doc.meta["title-meta"] = pandoc.MetaString(title_str)
    i = i + 1
  end

  -- Also accept a plain byline and date immediately before the abstract.
  local plain = blocks[i] and blocks[i].t == "Para"
    and blocks[i+1] and blocks[i+1].t == "Para"
    and blocks[i+2] and blocks[i+2].t == "Header" and stringify(blocks[i+2]) == "Abstract"
  local author_inlines = get_emph_para_content(blocks[i]) or (plain and blocks[i].content)
  if author_inlines then
    doc.meta.author = pandoc.MetaInlines(author_inlines)
    doc.meta["author-meta"] = pandoc.MetaString(stringify(author_inlines))
    i = i + 1
  end

  local date_inlines = get_emph_para_content(blocks[i]) or (plain and blocks[i].content)
  if date_inlines then
    doc.meta.date = pandoc.MetaInlines(date_inlines)
    i = i + 1
  end

  if blocks[i] and blocks[i].t == "Header" and blocks[i].level == 2 and stringify(blocks[i].content) == "Abstract" then
    i = i + 1
    local abs_blocks = {}
    while blocks[i] and not (blocks[i].t == "Header" and blocks[i].level <= 2) do
      table.insert(abs_blocks, walk_links(blocks[i], ctx))
      i = i + 1
    end
    doc.meta.abstract = pandoc.MetaBlocks(abs_blocks)
  end

  return i
end

-- Format a References bullet list with hanging indents instead of bullets.
local function append_references_list(out, blk, ctx)
  table.insert(out, pandoc.RawBlock("latex", "\\begin{reflist}"))
  for _, item in ipairs(blk.content) do
    local walked = walk_links(pandoc.Div(item), ctx)
    local item_inlines = {}
    for _, ib in ipairs(walked.content) do
      if ib.t == "Para" or ib.t == "Plain" then
        for _, inl in ipairs(ib.content) do
          table.insert(item_inlines, inl)
        end
      end
    end
    table.insert(out, pandoc.RawBlock("latex", "\\item " .. inlines_to_latex(item_inlines)))
  end
  table.insert(out, pandoc.RawBlock("latex", "\\end{reflist}"))
end

local function make_figure_block(raw_src, cap_inlines, ctx, numbered)
  local src = svg_to_pdf_path(raw_src, ctx)
  if numbered then
    local cap = walk_links(pandoc.Plain(cap_inlines), ctx).content
    -- Keep diagrams beside the reasoning that introduces them.
    return pandoc.RawBlock("latex", table.concat({
      "\\begin{center}\\begin{minipage}{\\linewidth}\\centering",
      "\\includegraphics[" .. FIGURE_GRAPHICS_OPTS .. "]{" .. src .. "}",
      "\\captionof*{figure}{" .. inlines_to_latex(cap) .. "}",
      "\\end{minipage}\\end{center}",
    }, "\n"))
  end
  local lines = {
    "\\begin{figure}[htbp]",
    "  \\centering",
    "  \\includegraphics[" .. FIGURE_GRAPHICS_OPTS .. "]{" .. src .. "}",
  }
  if cap_inlines then
    local walked_cap = walk_links(pandoc.Plain(cap_inlines), ctx).content
    table.insert(lines, "  \\caption{" .. inlines_to_latex(walked_cap) .. "}")
  end
  table.insert(lines, "\\end{figure}")
  return pandoc.RawBlock("latex", table.concat(lines, "\n"))
end

-- Wrap Axiom lists in an axiombox without bullet dots.
local function append_axiom_box(out, blk, ctx)
  local walked = walk_links(blk, ctx)
  table.insert(out, pandoc.RawBlock("latex", "\\begin{axiombox}"))
  for idx, item in ipairs(walked.content) do
    for _, ib in ipairs(item) do
      table.insert(out, ib)
    end
    if idx < #walked.content then
      table.insert(out, pandoc.RawBlock("latex", "\\vspace{0.35em}"))
    end
  end
  table.insert(out, pandoc.RawBlock("latex", "\\end{axiombox}"))
end

-- Wrap Definitions / Propositions / Theorems / Lemmas / Corollaries / Principles in a formalbox.
local function append_formal_box(out, blocks, start_idx, ctx)
  table.insert(out, pandoc.RawBlock("latex", "\\begin{formalbox}"))
  table.insert(out, walk_links(blocks[start_idx], ctx))
  local i = start_idx + 1
  -- Include immediately following display equations, ordered lists, or brief parenthetical notes.
  while blocks[i] do
    local nxt = blocks[i]
    if is_display_math_para(nxt) or nxt.t == "OrderedList" or is_parenthetical_remark(nxt) then
      table.insert(out, walk_links(nxt, ctx))
      i = i + 1
    else
      break
    end
  end
  table.insert(out, pandoc.RawBlock("latex", "\\end{formalbox}"))
  return i
end

function Pandoc(doc)
  local ctx = build_context(doc)
  local blocks = doc.blocks
  local out = {}
  local i = extract_front_matter(doc, ctx)
  local in_references = false
  local in_part = false
  local keep_instructions = false

  while i <= #blocks do
    local blk = blocks[i]
    local image_src = get_standalone_image_src(blk)

    -- Illustrated instructions can opt in until the next heading.
    if blk.t == "RawBlock" and blk.format == "html" and blk.text:match("^%s*<!%-%-") then
      if blk.text == "<!-- keep-instructions-with-figures -->" then
        keep_instructions = true
      end
      i = i + 1

    elseif blk.t == "Header" then
      keep_instructions = false
      if blk.level == 2 then
        local heading = stringify(blk.content)
        in_references = heading == "References" or heading == "Referenced Works"
        in_part = heading:match("^Part [IVX]+%.") ~= nil
        if in_part or heading:match("^Appendix %u:") then
          doc.meta["manual-sections"] = true
        end
      elseif in_part and blk.level == 4 then
        doc.meta["manual-subsubsections"] = true
      end
      table.insert(out, process_header(blk, in_part))
      i = i + 1

    elseif in_references and blk.t == "BulletList" then
      append_references_list(out, blk, ctx)
      i = i + 1

    elseif blk.t == "Table" and #blk.colspecs == 2 and stringify(blk.head):match("Lean declarations") then
      -- Long link targets distort the inferred column widths of the proof index.
      blk.colspecs = { { "AlignLeft", 0.25 }, { "AlignLeft", 0.75 } }
      table.insert(out, pandoc.walk_block(blk, { Link = function(el) return rewrite_link(el, ctx) end }))
      i = i + 1

    elseif image_src then
      local cap_inlines, numbered = extract_figure_caption(blocks[i + 1])
      local group = keep_instructions and numbered and out[#out] and out[#out].t == "Para"
      if group then
        table.insert(out, #out, pandoc.RawBlock("latex", "\\begin{minipage}{\\linewidth}"))
      end
      table.insert(out, make_figure_block(image_src, cap_inlines, ctx, numbered))
      if group then
        table.insert(out, pandoc.RawBlock("latex", "\\end{minipage}"))
      end
      i = i + (cap_inlines and 2 or 1)

    elseif is_axiom_list(blk) then
      append_axiom_box(out, blk, ctx)
      i = i + 1

    elseif is_formal_statement_start(blk) then
      i = append_formal_box(out, blocks, i, ctx)

    else
      table.insert(out, walk_links(blk, ctx))
      i = i + 1
    end
  end

  return pandoc.Pandoc(out, doc.meta)
end
