"use client";

import React from "react";

/**
 * Opsi 3: Ornamen ukiran Minangkabau (motif kaluak paku / daun pakis)
 * untuk digunakan sebagai dekorasi halus di sidebar atau header.
 */
export function MinangOrnament({ className = "" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 200 24"
      className={`minang-ornament ${className}`}
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      preserveAspectRatio="xMidYMid meet"
    >
      {/* Motif Kaluak Paku — Spiral fern pattern */}
      {/* Left side spirals */}
      <path
        d="M10 12 C15 4, 25 4, 30 12 C35 20, 25 20, 20 12"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1.2"
        strokeLinecap="round"
        fill="none"
      />
      <path
        d="M30 12 C35 6, 43 6, 48 12 C53 18, 43 18, 38 12"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1.2"
        strokeLinecap="round"
        fill="none"
      />
      <path
        d="M48 12 C53 6, 61 6, 66 12 C71 18, 61 18, 56 12"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1.2"
        strokeLinecap="round"
        fill="none"
      />

      {/* Center diamond */}
      <path
        d="M90 4 L100 12 L90 20 L80 12 Z"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1.2"
        strokeLinejoin="round"
        fill="none"
      />
      <circle cx="100" cy="12" r="2.5" stroke="var(--raso-ornament-stroke)" strokeWidth="1" fill="none" />

      {/* Right side spirals (mirrored) */}
      <path
        d="M190 12 C185 4, 175 4, 170 12 C165 20, 175 20, 180 12"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1.2"
        strokeLinecap="round"
        fill="none"
      />
      <path
        d="M170 12 C165 6, 157 6, 152 12 C147 18, 157 18, 162 12"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1.2"
        strokeLinecap="round"
        fill="none"
      />
      <path
        d="M152 12 C147 6, 139 6, 134 12 C129 18, 139 18, 144 12"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1.2"
        strokeLinecap="round"
        fill="none"
      />

      {/* Connecting lines */}
      <line x1="66" y1="12" x2="80" y2="12" stroke="var(--raso-ornament-stroke)" strokeWidth="1" />
      <line x1="110" y1="12" x2="134" y2="12" stroke="var(--raso-ornament-stroke)" strokeWidth="1" />
      
      {/* Small dots */}
      <circle cx="73" cy="12" r="1.5" fill="var(--raso-ornament-stroke)" />
      <circle cx="122" cy="12" r="1.5" fill="var(--raso-ornament-stroke)" />
    </svg>
  );
}

/**
 * Versi pendek / kecil dari ornamen — untuk digunakan di header.
 */
export function MinangOrnamentSmall({ className = "" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 80 16"
      className={`minang-ornament ${className}`}
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      preserveAspectRatio="xMidYMid meet"
    >
      {/* Left spiral */}
      <path
        d="M8 8 C12 2, 20 2, 24 8 C28 14, 20 14, 16 8"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1.2"
        strokeLinecap="round"
        fill="none"
      />
      {/* Center diamond */}
      <path
        d="M36 3 L40 8 L36 13 L32 8 Z"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1"
        strokeLinejoin="round"
        fill="none"
      />
      <circle cx="40" cy="8" r="1.5" stroke="var(--raso-ornament-stroke)" strokeWidth="0.8" fill="none" />
      {/* Right spiral (mirrored) */}
      <path
        d="M72 8 C68 2, 60 2, 56 8 C52 14, 60 14, 64 8"
        stroke="var(--raso-ornament-stroke)"
        strokeWidth="1.2"
        strokeLinecap="round"
        fill="none"
      />
      {/* Connecting lines */}
      <line x1="24" y1="8" x2="32" y2="8" stroke="var(--raso-ornament-stroke)" strokeWidth="0.8" />
      <line x1="44" y1="8" x2="56" y2="8" stroke="var(--raso-ornament-stroke)" strokeWidth="0.8" />
    </svg>
  );
}
