// Markdown — tiny safe renderer for agent replies: headings, bold, bullets,
// numbered lists, tables, links. No HTML injection (React text nodes only).
import React from 'react'

function inline(text, keyPrefix) {
  const parts = []
  const re = /(\*\*[^*]+\*\*|\[[^\]]+\]\(https?:[^)\s]+\)|`[^`]+`)/g
  let last = 0, m, i = 0
  while ((m = re.exec(text))) {
    if (m.index > last) parts.push(text.slice(last, m.index))
    const tok = m[0]
    if (tok.startsWith('**')) parts.push(<strong key={`${keyPrefix}-${i++}`}>{tok.slice(2, -2)}</strong>)
    else if (tok.startsWith('`')) parts.push(<code key={`${keyPrefix}-${i++}`}>{tok.slice(1, -1)}</code>)
    else {
      const [, label, url] = tok.match(/\[([^\]]+)\]\((https?:[^)\s]+)\)/)
      parts.push(<a key={`${keyPrefix}-${i++}`} href={url} target="_blank" rel="noreferrer">{label}</a>)
    }
    last = m.index + tok.length
  }
  if (last < text.length) parts.push(text.slice(last))
  return parts
}

export default function Markdown({ text }) {
  if (!text) return null
  const lines = String(text).split('\n')
  const blocks = []
  let list = null, table = null
  const flushList = () => { if (list) { blocks.push(list); list = null } }
  const flushTable = () => { if (table) { blocks.push(table); table = null } }

  lines.forEach((raw, idx) => {
    const line = raw.trimEnd()
    const key = `b${idx}`
    if (/^\|.*\|$/.test(line.trim())) {
      flushList()
      const cells = line.trim().slice(1, -1).split('|').map((c) => c.trim())
      if (cells.every((c) => /^:?-{2,}:?$/.test(c))) return // separator row
      if (!table) table = { type: 'table', rows: [], key }
      table.rows.push(cells)
      return
    }
    flushTable()
    const heading = line.match(/^(#{1,4})\s+(.*)/)
    const bullet = line.match(/^\s*[-*•]\s+(.*)/)
    const numbered = line.match(/^\s*\d+[.)]\s+(.*)/)
    if (heading) {
      flushList()
      const level = Math.min(4, heading[1].length + 1)
      blocks.push(React.createElement(`h${level}`, { key, className: 'md-h' }, inline(heading[2], key)))
    } else if (bullet || numbered) {
      const item = (bullet || numbered)[1]
      if (!list || list.ordered !== Boolean(numbered)) { flushList(); list = { type: 'list', ordered: Boolean(numbered), items: [], key } }
      list.items.push(item)
    } else if (line.trim()) {
      flushList()
      blocks.push(<p key={key}>{inline(line, key)}</p>)
    } else flushList()
  })
  flushList(); flushTable()

  return (
    <div className="md">
      {blocks.map((b, i) => {
        if (React.isValidElement(b)) return b
        if (b.type === 'list') {
          const Tag = b.ordered ? 'ol' : 'ul'
          return <Tag key={b.key || i}>{b.items.map((it, j) => <li key={j}>{inline(it, `${i}-${j}`)}</li>)}</Tag>
        }
        if (b.type === 'table') {
          const [head, ...rows] = b.rows
          return (
            <div className="md-table-wrap" key={b.key || i}>
              <table className="md-table">
                <thead><tr>{head.map((c, j) => <th key={j}>{inline(c, `h${j}`)}</th>)}</tr></thead>
                <tbody>{rows.map((r, ri) => <tr key={ri}>{r.map((c, j) => <td key={j}>{inline(c, `${ri}-${j}`)}</td>)}</tr>)}</tbody>
              </table>
            </div>
          )
        }
        return null
      })}
    </div>
  )
}
