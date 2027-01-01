// useRotatingWord — cycles words for the hero headline. Pauses when tab hidden.
import { useEffect, useState } from 'react'

export default function useRotatingWord(words, interval = 2600) {
  const [index, setIndex] = useState(0)
  useEffect(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const id = setInterval(() => {
      if (!document.hidden) setIndex((i) => (i + 1) % words.length)
    }, interval)
    return () => clearInterval(id)
  }, [words, interval])
  return words[index]
}
