-- Pandoc Lua filter for converting Relational Foundations Markdown papers
-- into clean, publication-grade LaTeX.

local stringify = pandoc.utils.stringify

-- Metadata supplied by build.py
local repo_url = ""
local paper_rel_dir = ""
local fig_subdir = "figures/pdf"
local valid_header_ids = {}

-- Normalize POSIX relative path segments (handles ../ and ./)
local function normpath(base_dir, rel_path)
  local combined
  if base_dir == "" or base_dir == "." then
    combined = rel_path
  else
    combined = base_dir .. "/" .. rel_path
  end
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

-- Check if a block is a standalone image paragraph
local function get_standalone_image(blk)
  if blk.t == "Para" and #blk.content == 1 and blk.content[1].t == "Image" then
    return blk.content[1]
  end
  if blk.t == "Figure" then
    return blk
  end
  return nil
end

-- Check if a Para starts with *Figure N.* and return remaining caption inlines
local function extract_figure_caption(blk)
  if blk.t ~= "Para" or #blk.content == 0 then
    return nil
  end
  local first = blk.content[1]
  if first.t == "Emph" then
    local label = stringify(first)
    if label:match("^Figure%s+%d+%.?$") then
      local caption = {}
      local start_idx = 2
      if blk.content[2] and blk.content[2].t == "Space" then
        start_idx = 3
      end
      for i = start_idx, #blk.content do
        table.insert(caption, blk.content[i])
      end
      return caption
    end
  end
  return nil
end

-- Check if a BulletList is an Axiom block (all items start with **Axiom N...**)
local function is_axiom_list(blk)
  if blk.t ~= "BulletList" or #blk.content == 0 then
    return false
  end
  for _, item in ipairs(blk.content) do
    if #item == 0 then return false end
    local first_blk = item[1]
    if first_blk.t ~= "Para" and first_blk.t ~= "Plain" then return false end
    if #first_blk.content == 0 or first_blk.content[1].t ~= "Strong" then return false end
    local lead = stringify(first_blk.content[1])
    if not lead:match("^Axiom%s+%d+") then
      return false
    end
  end
  return true
end

-- Check if a Para begins a formal statement (Definition/Proposition/Theorem/Lemma/Corollary)
local function is_formal_statement_start(blk)
  if blk.t ~= "Para" or #blk.content == 0 then
    return false
  end
  local first = blk.content[1]
  if first.t == "Strong" then
    local lead = stringify(first)
    if lead:match("^Definition%s+%d+")
      or lead:match("^Proposition%s+%d+")
      or lead:match("^Theorem%s+%d+")
      or lead:match("^Theorem%s*%(")
      or lead:match("^Lemma%s+%d+")
      or lead:match("^Corollary%s+%d+")
      or lead:match("^Principle%s+%d+")
    then
      return true
    end
  end
  return false
end

-- Check if a block is a display-math-only paragraph
local function is_display_math_para(blk)
  if blk.t ~= "Para" or #blk.content ~= 1 then
    return false
  end
  return blk.content[1].t == "Math" and blk.content[1].mathtype == "DisplayMath"
end

-- Check if a Para begins with *Proof.*
local function is_proof_para(blk)
  if blk.t ~= "Para" or #blk.content == 0 then
    return false
  end
  local first = blk.content[1]
  if first.t == "Emph" then
    local lead = stringify(first)
    if lead:match("^Proof%.?$") then
      return true
    end
  end
  return false
end

-- Check if a Para is a brief parenthetical remark directly following a formal statement
local function is_parenthetical_remark(blk)
  if blk.t ~= "Para" or #blk.content == 0 then
    return false
  end
  local txt = stringify(blk)
  return txt:match("^%(") ~= nil and #txt < 180
end

-- Convert Pandoc inlines to raw LaTeX string
local function inlines_to_latex(inlines)
  local doc = pandoc.Pandoc({ pandoc.Plain(inlines) })
  local rendered = pandoc.write(doc, "latex")
  return rendered:gsub("%s+$", "")
end

-- Check if a Link points to a Lean file (before URL rewrite)
local function is_lean_link(el)
  if el.t ~= "Link" or not el.target then
    return false
  end
  return el.target:match("%.lean") ~= nil or el.target:match("lean/") ~= nil
end

-- Check whether the inline immediately before a Lean link indicates a standalone citation
local function precedes_standalone_lean(prev)
  if not prev then
    return true
  end
  if prev.t == "Math" then
    return prev.text:match("\\blacksquare%s*$") ~= nil
  end
  if prev.t == "Str" then
    -- Ends with sentence punctuation or closing paren/bracket (but NOT opening paren)
    return prev.text:match("[%.%?!:%]%)]$") ~= nil
  end
  if prev.t == "Emph" or prev.t == "Strong" then
    return stringify(prev):match("[%.%?!:%]%)]$") ~= nil
  end
  return false
end

-- Rewrite relative links into full GitHub URLs
local function rewrite_link(el)
  local target = el.target
  if not target or target == "" then
    return el
  end
  if target:match("^https?://") or target:match("^mailto:") then
    return el
  end
  if target:match("^#") then
    local frag = target:sub(2)
    if not valid_header_ids[frag] then
      local stripped = frag:gsub("^%d+%-", "")
      if valid_header_ids[stripped] then
        el.target = "#" .. stripped
      end
    end
    return el
  end
  if repo_url ~= "" then
    local path_part, anchor = target:match("^([^#]+)(#.*)$")
    if not path_part then
      path_part = target
      anchor = ""
    end
    local norm = normpath(paper_rel_dir, path_part)
    -- Directories link to /tree/main/, files to /blob/main/
    local base = repo_url
    if path_part:sub(-1) == "/" then
      base = base:gsub("/blob/", "/tree/")
    end
    el.target = base .. "/" .. norm .. anchor
  end
  return el
end

-- Walk an inline list: auto-link bare https:// URLs, bracket standalone Lean citations, rewrite relative links
local function process_inlines(inlines)
  local out = {}
  local i = 1
  while i <= #inlines do
    local el = inlines[i]

    -- Auto-wrap bare URLs (e.g., https://doi.org/...) in \url{...} so xurl breaks cleanly
    if el.t == "Str" and el.text:match("^https?://") then
      local url, trail = el.text:match("^(https?://[^%),;]+)(.*)$")
      if url then
        table.insert(out, pandoc.RawInline("latex", "\\url{" .. url .. "}"))
        if trail and trail ~= "" then
          table.insert(out, pandoc.Str(trail))
        end
        i = i + 1
      else
        table.insert(out, el)
        i = i + 1
      end

    -- Detect standalone Lean proof citations (single or middot-separated cluster)
    elseif is_lean_link(el) then
      -- Find previous non-Space inline in `out`
      local prev = nil
      for k = #out, 1, -1 do
        if out[k].t ~= "Space" and out[k].t ~= "SoftBreak" then
          prev = out[k]
          break
        end
      end

      if precedes_standalone_lean(prev) then
        local cluster = { rewrite_link(el) }
        local j = i + 1
        -- Absorb any following " · [Lean link]" items
        while j + 2 <= #inlines
          and (inlines[j].t == "Space" or inlines[j].t == "SoftBreak")
          and inlines[j + 1].t == "Str" and inlines[j + 1].text == "·"
          and (inlines[j + 2].t == "Space" or inlines[j + 2].t == "SoftBreak")
          and j + 3 <= #inlines
          and is_lean_link(inlines[j + 3])
        do
          table.insert(cluster, pandoc.Space())
          table.insert(cluster, pandoc.Str("·"))
          table.insert(cluster, pandoc.Space())
          table.insert(cluster, rewrite_link(inlines[j + 3]))
          j = j + 4
        end
        local cluster_tex = inlines_to_latex(cluster)
        table.insert(out, pandoc.RawInline("latex", "\\leancite{" .. cluster_tex .. "}"))
        i = j
      else
        table.insert(out, rewrite_link(el))
        i = i + 1
      end

    elseif el.t == "Link" then
      table.insert(out, rewrite_link(el))
      i = i + 1

    else
      table.insert(out, el)
      i = i + 1
    end
  end
  return out
end

local function walk_links(blk)
  return pandoc.walk_block(blk, { Inlines = process_inlines })
end

-- Rewrite SVG image path to converted vector PDF path
local function svg_to_pdf_path(src)
  local basename = src:match("([^/]+)%.svg$")
  if basename then
    return fig_subdir .. "/" .. basename .. ".pdf"
  end
  return src
end

-- Strip manual numbering prefix from numbered headings so LaTeX numbers cleanly
local function process_header(hdr)
  local full = stringify(hdr.content)
  if hdr.level == 2 or hdr.level == 3 or hdr.level == 4 then
    -- Check if heading starts with a section number like "1. " or "2.1 "
    local first = hdr.content[1]
    if first and first.t == "Str" and first.text:match("^%d+[%.%d]*%.?$") then
      table.remove(hdr.content, 1)
      if hdr.content[1] and hdr.content[1].t == "Space" then
        table.remove(hdr.content, 1)
      end
      -- Shift Markdown H2 -> LaTeX \section (level 1), H3 -> \subsection (level 2)
      hdr.level = hdr.level - 1
      return hdr
    else
      -- Unnumbered heading (e.g., References, Open Questions)
      hdr.level = hdr.level - 1
      hdr.classes:insert("unnumbered")
      return hdr
    end
  end
  return hdr
end

function Pandoc(doc)
  -- Read configuration from Pandoc metadata (-M flags)
  if doc.meta["repo-url"] then
    repo_url = stringify(doc.meta["repo-url"])
  end
  if doc.meta["paper-rel-dir"] then
    paper_rel_dir = stringify(doc.meta["paper-rel-dir"])
  end
  if doc.meta["fig-subdir"] then
    fig_subdir = stringify(doc.meta["fig-subdir"])
  end

  -- Collect all Pandoc header identifiers so GitHub-style numbered anchors
  -- (e.g., #41-geometric-schedules-...) map cleanly to Pandoc's \label{...}.
  valid_header_ids = {}
  for _, b in ipairs(doc.blocks) do
    if b.t == "Header" and b.identifier and b.identifier ~= "" then
      valid_header_ids[b.identifier] = true
    end
  end

  local blocks = doc.blocks
  local out = {}
  local i = 1

  -- 1. Extract leading H1 as Title (+ optional Subtitle on ": ")
  if blocks[i] and blocks[i].t == "Header" and blocks[i].level == 1 then
    local title_str = stringify(blocks[i].content)
    local main_t, sub_t = title_str:match("^(.-):%s+(.+)$")
    if main_t and sub_t then
      doc.meta.title = pandoc.MetaInlines({ pandoc.Str(main_t) })
      doc.meta.subtitle = pandoc.MetaInlines({ pandoc.Str(sub_t) })
      doc.meta.shorttitle = pandoc.MetaInlines({ pandoc.Str(main_t) })
      doc.meta["title-meta"] = pandoc.MetaString(title_str)
    else
      doc.meta.title = pandoc.MetaInlines(blocks[i].content)
      doc.meta.shorttitle = pandoc.MetaInlines(blocks[i].content)
      doc.meta["title-meta"] = pandoc.MetaString(title_str)
    end
    i = i + 1
  end

  -- 2. Extract author byline (italic paragraph immediately after H1)
  if blocks[i] and blocks[i].t == "Para" and #blocks[i].content == 1 and blocks[i].content[1].t == "Emph" then
    local author_inlines = blocks[i].content[1].content
    doc.meta.author = pandoc.MetaInlines(author_inlines)
    doc.meta["author-meta"] = pandoc.MetaString(stringify(author_inlines))
    i = i + 1
  end

  -- 2b. Extract optional date line (italic paragraph immediately after author)
  if blocks[i] and blocks[i].t == "Para" and #blocks[i].content == 1 and blocks[i].content[1].t == "Emph" then
    local date_inlines = blocks[i].content[1].content
    doc.meta.date = pandoc.MetaInlines(date_inlines)
    i = i + 1
  end

  -- 3. Extract ## Abstract section into metadata
  if blocks[i] and blocks[i].t == "Header" and blocks[i].level == 2 and stringify(blocks[i].content) == "Abstract" then
    i = i + 1
    local abs_blocks = {}
    while blocks[i] and not (blocks[i].t == "Header" and blocks[i].level <= 2) do
      local b = walk_links(blocks[i])
      table.insert(abs_blocks, b)
      i = i + 1
    end
    doc.meta.abstract = pandoc.MetaBlocks(abs_blocks)
  end

  -- 4. Walk remaining blocks
  local in_references = false
  while i <= #blocks do
    local blk = blocks[i]

    -- Skip raw HTML comments
    if blk.t == "RawBlock" and blk.format == "html" and blk.text:match("^%s*<!%-%-") then
      i = i + 1

    -- Track References section
    elseif blk.t == "Header" and blk.level == 2 and stringify(blk.content) == "References" then
      in_references = true
      table.insert(out, process_header(blk))
      i = i + 1

    -- Format References list with hanging indents instead of bullets
    elseif in_references and blk.t == "BulletList" then
      table.insert(out, pandoc.RawBlock("latex", "\\begin{reflist}"))
      for _, item in ipairs(blk.content) do
        local walked = walk_links(pandoc.Div(item))
        local item_inlines = {}
        for _, ib in ipairs(walked.content) do
          if ib.t == "Para" or ib.t == "Plain" then
            for _, inl in ipairs(ib.content) do
              table.insert(item_inlines, inl)
            end
          end
        end
        local item_tex = inlines_to_latex(item_inlines)
        table.insert(out, pandoc.RawBlock("latex", "\\item " .. item_tex))
      end
      table.insert(out, pandoc.RawBlock("latex", "\\end{reflist}"))
      i = i + 1

    -- Pair standalone image + following *Figure N.* caption into a real LaTeX figure
    elseif get_standalone_image(blk) then
      local img = get_standalone_image(blk)
      local src = ""
      if img.t == "Image" then
        src = svg_to_pdf_path(img.src)
      elseif img.t == "Figure" then
        pandoc.walk_block(img, {
          Image = function(im)
            src = svg_to_pdf_path(im.src)
          end
        })
      end
      local cap_inlines = nil
      if blocks[i + 1] then
        cap_inlines = extract_figure_caption(blocks[i + 1])
      end
      if cap_inlines then
        local walked_cap = walk_links(pandoc.Plain(cap_inlines)).content
        local cap_tex = inlines_to_latex(walked_cap)
        local fig_tex = table.concat({
          "\\begin{figure}[htbp]",
          "  \\centering",
          "  \\includegraphics[width=0.86\\textwidth,height=0.38\\textheight,keepaspectratio]{" .. src .. "}",
          "  \\caption{" .. cap_tex .. "}",
          "\\end{figure}"
        }, "\n")
        table.insert(out, pandoc.RawBlock("latex", fig_tex))
        i = i + 2
      else
        local fig_tex = table.concat({
          "\\begin{figure}[htbp]",
          "  \\centering",
          "  \\includegraphics[width=0.86\\textwidth,height=0.38\\textheight,keepaspectratio]{" .. src .. "}",
          "\\end{figure}"
        }, "\n")
        table.insert(out, pandoc.RawBlock("latex", fig_tex))
        i = i + 1
      end

    -- Wrap Axiom lists in a clean axiombox
    elseif is_axiom_list(blk) then
      local walked = walk_links(blk)
      table.insert(out, pandoc.RawBlock("latex", "\\begin{axiombox}"))
      -- Render items cleanly without bullet dots
      for idx, item in ipairs(walked.content) do
        for _, ib in ipairs(item) do
          table.insert(out, ib)
        end
        if idx < #walked.content then
          table.insert(out, pandoc.RawBlock("latex", "\\vspace{0.35em}"))
        end
      end
      table.insert(out, pandoc.RawBlock("latex", "\\end{axiombox}"))
      i = i + 1

    -- Wrap Definitions / Propositions / Theorems / Lemmas / Corollaries in formalbox
    elseif is_formal_statement_start(blk) then
      table.insert(out, pandoc.RawBlock("latex", "\\begin{formalbox}"))
      table.insert(out, walk_links(blk))
      i = i + 1
      -- Include immediately following display equations, ordered/bullet item lists, or brief parenthetical notes
      while blocks[i] do
        local nxt = blocks[i]
        if is_display_math_para(nxt) or nxt.t == "OrderedList" or is_parenthetical_remark(nxt) then
          table.insert(out, walk_links(nxt))
          i = i + 1
        else
          break
        end
      end
      table.insert(out, pandoc.RawBlock("latex", "\\end{formalbox}"))

    -- Regular headers
    elseif blk.t == "Header" then
      table.insert(out, process_header(blk))
      i = i + 1

    -- Everything else: rewrite links and emit
    else
      table.insert(out, walk_links(blk))
      i = i + 1
    end
  end

  return pandoc.Pandoc(out, doc.meta)
end
