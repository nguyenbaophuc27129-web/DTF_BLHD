/**
 * STEG-SHIELD - PanicButton Component
 * Quick switch to fake study page (Ctrl+Shift+X or F1)
 */

'use client'

import { useEffect } from 'react'
import { useHotkeys } from 'react-hotkeys-hook'

interface PanicButtonProps {
  onActivate: () => void
}

export default function PanicButton({ onActivate }: PanicButtonProps) {
  // Hotkey: Ctrl+Shift+X
  useHotkeys('ctrl+shift+x', (e) => {
    e.preventDefault()
    onActivate()
  })

  // Hotkey: F1
  useHotkeys('f1', (e) => {
    e.preventDefault()
    onActivate()
  })

  return null // No UI, just hotkey listener
}
