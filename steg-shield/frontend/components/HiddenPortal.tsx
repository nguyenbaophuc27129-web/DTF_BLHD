/**
 * STEG-SHIELD - HiddenPortal Component
 * Easter Egg activation for secure portal
 * User must press and hold for 3 seconds to activate
 */

'use client'

import { useState, useEffect, useRef, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

interface HiddenPortalProps {
  onActivate: () => void
}

export default function HiddenPortal({ onActivate }: HiddenPortalProps) {
  const [isHolding, setIsHolding] = useState(false)
  const [progress, setProgress] = useState(0)
  const [showHint, setShowHint] = useState(false)
  const holdTimer = useRef<NodeJS.Timeout>()
  const progressInterval = useRef<NodeJS.Timeout>()

  // Start holding
  const startHold = useCallback(() => {
    setIsHolding(true)
    setShowHint(false)

    // Progress animation
    let p = 0
    progressInterval.current = setInterval(() => {
      p += 100 / (3000 / 50) // 3000ms total, 50ms intervals
      setProgress(p)

      if (p >= 100) {
        clearInterval(progressInterval.current)
        onActivate()
      }
    }, 50)

    // Safety timeout
    holdTimer.current = setTimeout(() => {
      clearInterval(progressInterval.current)
      setIsHolding(false)
      setProgress(0)
    }, 3000)
  }, [onActivate])

  // Stop holding
  const stopHold = useCallback(() => {
    setIsHolding(false)
    setProgress(0)
    if (holdTimer.current) clearTimeout(holdTimer.current)
    if (progressInterval.current) clearInterval(progressInterval.current)
  }, [])

  // Mouse/Touch events
  const handleMouseDown = () => startHold()
  const handleMouseUp = () => stopHold()
  const handleMouseLeave = () => stopHold()
  const handleTouchStart = (e: React.TouchEvent) => {
    e.preventDefault()
    startHold()
  }
  const handleTouchEnd = () => stopHold()

  // Show hint after 10 seconds on page
  useEffect(() => {
    const hintTimer = setTimeout(() => setShowHint(true), 10000)
    return () => clearTimeout(hintTimer)
  }, [])

  return (
    <>
      {/* Invisible trigger area - positioned at bottom right */}
      <div
        className="fixed bottom-4 right-4 w-12 h-12 opacity-0 cursor-pointer z-50"
        onMouseDown={handleMouseDown}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseLeave}
        onTouchStart={handleTouchStart}
        onTouchEnd={handleTouchEnd}
        aria-label="Activate secure portal"
      />

      {/* Progress indicator (only visible when holding) */}
      <AnimatePresence>
        {isHolding && (
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            className="fixed bottom-6 right-6 z-50"
          >
            <div className="relative w-16 h-16">
              <svg className="w-16 h-16 transform -rotate-90">
                <circle
                  cx="32"
                  cy="32"
                  r="28"
                  stroke="#e5e7eb"
                  strokeWidth="4"
                  fill="none"
                />
                <circle
                  cx="32"
                  cy="32"
                  r="28"
                  stroke="#0ea5e9"
                  strokeWidth="4"
                  fill="none"
                  strokeDasharray={`${(progress / 100) * 175.93} 175.93`}
                  strokeLinecap="round"
                />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <span className="text-sm font-semibold text-blue-600">
                  {Math.round(progress)}%
                </span>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Hint tooltip */}
      <AnimatePresence>
        {showHint && !isHolding && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
            className="fixed bottom-6 right-6 z-40"
          >
            <div className="bg-gray-800 text-white px-4 py-2 rounded-lg shadow-lg text-sm">
              Giữ tại đây để mở lá chắn 🔒
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  )
}
