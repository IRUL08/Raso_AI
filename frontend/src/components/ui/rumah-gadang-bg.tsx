"use client";

import React from "react";

/**
 * Opsi 1: Siluet Rumah Gadang sebagai watermark background.
 * Dirender sebagai SVG transparan yang mengambang di area chat.
 */
export function RumahGadangBg() {
  return (
    <div className="rumah-gadang-bg pointer-events-none absolute inset-0 flex items-center justify-center overflow-hidden z-0">
      <svg
        viewBox="0 0 800 500"
        className="rumah-gadang-svg w-[60%] max-w-[700px] opacity-[var(--raso-rumah-gadang-opacity)]"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
      >
        {/* Atap Gonjong (Curved Roof) */}
        <path
          d="M400 40 C380 40, 340 80, 280 120 C240 148, 200 170, 160 185 C140 192, 110 198, 80 190 C60 184, 40 160, 30 130 C25 115, 22 95, 28 80"
          stroke="var(--raso-rumah-gadang-stroke)"
          strokeWidth="2.5"
          strokeLinecap="round"
          fill="none"
        />
        <path
          d="M400 40 C420 40, 460 80, 520 120 C560 148, 600 170, 640 185 C660 192, 690 198, 720 190 C740 184, 760 160, 770 130 C775 115, 778 95, 772 80"
          stroke="var(--raso-rumah-gadang-stroke)"
          strokeWidth="2.5"
          strokeLinecap="round"
          fill="none"
        />

        {/* Gonjong Kiri Luar */}
        <path
          d="M28 80 C22 60, 15 35, 5 10"
          stroke="var(--raso-rumah-gadang-stroke)"
          strokeWidth="2"
          strokeLinecap="round"
          fill="none"
        />
        {/* Gonjong Kanan Luar */}
        <path
          d="M772 80 C778 60, 785 35, 795 10"
          stroke="var(--raso-rumah-gadang-stroke)"
          strokeWidth="2"
          strokeLinecap="round"
          fill="none"
        />

        {/* Gonjong Tengah */}
        <path
          d="M400 40 C398 30, 396 18, 400 5"
          stroke="var(--raso-rumah-gadang-stroke)"
          strokeWidth="2"
          strokeLinecap="round"
          fill="none"
        />

        {/* Inner Gonjong Kiri */}
        <path
          d="M160 185 C155 175, 148 160, 140 140 C135 125, 128 105, 122 85"
          stroke="var(--raso-rumah-gadang-stroke)"
          strokeWidth="1.8"
          strokeLinecap="round"
          fill="none"
        />
        {/* Inner Gonjong Kanan */}
        <path
          d="M640 185 C645 175, 652 160, 660 140 C665 125, 672 105, 678 85"
          stroke="var(--raso-rumah-gadang-stroke)"
          strokeWidth="1.8"
          strokeLinecap="round"
          fill="none"
        />

        {/* Garis Atap Bawah */}
        <path
          d="M80 190 L160 185 L280 120 L400 100 L520 120 L640 185 L720 190"
          stroke="var(--raso-rumah-gadang-stroke)"
          strokeWidth="2"
          strokeLinecap="round"
          fill="none"
        />

        {/* Badan Rumah */}
        <rect
          x="120"
          y="200"
          width="560"
          height="200"
          rx="4"
          stroke="var(--raso-rumah-gadang-stroke)"
          strokeWidth="2"
          fill="none"
        />

        {/* Atap ke Badan transisi */}
        <line x1="80" y1="190" x2="120" y2="200" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="2" />
        <line x1="720" y1="190" x2="680" y2="200" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="2" />

        {/* Tiang-tiang */}
        <line x1="200" y1="200" x2="200" y2="400" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.5" />
        <line x1="350" y1="200" x2="350" y2="400" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.5" />
        <line x1="450" y1="200" x2="450" y2="400" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.5" />
        <line x1="600" y1="200" x2="600" y2="400" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.5" />

        {/* Jendela Kiri */}
        <rect x="220" y="260" width="60" height="80" rx="3" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.5" fill="none" />
        <line x1="250" y1="260" x2="250" y2="340" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1" />
        <line x1="220" y1="300" x2="280" y2="300" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1" />

        {/* Pintu Tengah */}
        <rect x="370" y="270" width="60" height="130" rx="3" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.5" fill="none" />
        <path d="M370 270 Q400 250 430 270" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.5" fill="none" />

        {/* Jendela Kanan */}
        <rect x="520" y="260" width="60" height="80" rx="3" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.5" fill="none" />
        <line x1="550" y1="260" x2="550" y2="340" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1" />
        <line x1="520" y1="300" x2="580" y2="300" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1" />

        {/* Kolong (Tiang penyangga bawah) */}
        <line x1="150" y1="400" x2="150" y2="460" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.8" />
        <line x1="300" y1="400" x2="300" y2="460" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.8" />
        <line x1="500" y1="400" x2="500" y2="460" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.8" />
        <line x1="650" y1="400" x2="650" y2="460" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.8" />

        {/* Garis tanah */}
        <line x1="100" y1="460" x2="700" y2="460" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.5" strokeLinecap="round" />

        {/* Ornamen atap sederhana */}
        <circle cx="400" cy="100" r="6" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1.2" fill="none" />
        <circle cx="300" cy="135" r="4" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1" fill="none" />
        <circle cx="500" cy="135" r="4" stroke="var(--raso-rumah-gadang-stroke)" strokeWidth="1" fill="none" />
      </svg>
    </div>
  );
}
