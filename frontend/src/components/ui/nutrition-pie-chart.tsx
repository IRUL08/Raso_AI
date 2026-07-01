"use client";

import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import { useTheme } from '@/components/theme-provider';

interface NutritionData {
  Protein?: number;
  Lemak?: number;
  Karbohidrat?: number;
  [key: string]: number | undefined;
}

interface NutritionPieChartProps {
  dataString: string;
}

const COLORS = ['#d9a03d', '#34d399', '#60a5fa', '#f87171', '#a78bfa'];

export function NutritionPieChart({ dataString }: NutritionPieChartProps) {
  const { theme } = useTheme();
  let parsedData: NutritionData = {};
  
  try {
    parsedData = JSON.parse(dataString);
  } catch (error) {
    // Fallback parsing using regex in case of trailing commas or slight malformations
    const fallbackData: NutritionData = {};
    const regex = /"([^"]+)"\s*:\s*([\d.]+)/g;
    let match;
    let found = false;
    while ((match = regex.exec(dataString)) !== null) {
      fallbackData[match[1]] = parseFloat(match[2]);
      found = true;
    }
    
    if (found) {
      parsedData = fallbackData;
    } else {
      // If still streaming or completely invalid
      return (
        <div
          className="w-full h-24 mt-4 rounded-2xl p-4 flex items-center justify-center backdrop-blur-sm"
          style={{
            background: "var(--raso-bg-chart)",
            border: "1px solid var(--raso-border)",
          }}
        >
          <div className="flex items-center gap-3">
            <div className="flex gap-1">
              <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: "var(--raso-accent)" }} />
              <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: "var(--raso-accent)", animationDelay: '0.2s' }} />
              <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: "var(--raso-accent)", animationDelay: '0.4s' }} />
            </div>
            <span className="text-[11px] font-medium tracking-wide" style={{ color: "var(--raso-text-muted)" }}>
              Menyiapkan grafik gizi...
            </span>
          </div>
        </div>
      );
    }
  }

  const chartData = Object.keys(parsedData)
    .filter(key => parsedData[key] !== undefined && parsedData[key]! > 0)
    .map((key) => ({
      name: key,
      value: parsedData[key],
    }));

  if (chartData.length === 0) return null;

  const isDark = theme === "dark";

  return (
    <div
      className="w-full mt-4 rounded-2xl p-5 backdrop-blur-sm animate-scale-in"
      style={{
        background: "var(--raso-bg-chart)",
        border: "1px solid var(--raso-border)",
      }}
    >
      <h3
        className="text-[13px] font-semibold text-center mb-1 tracking-wide uppercase"
        style={{ color: "var(--raso-text-secondary)" }}
      >
        Komposisi Makronutrisi
      </h3>
      <p className="text-[10px] text-center mb-3" style={{ color: "var(--raso-text-muted)" }}>
        per 100g sajian
      </p>
      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              innerRadius={55}
              outerRadius={78}
              paddingAngle={4}
              dataKey="value"
              stroke="none"
              cornerRadius={4}
            >
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip 
              contentStyle={{ 
                backgroundColor: isDark ? '#1a1a1f' : '#ffffff', 
                borderColor: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.08)', 
                borderRadius: '12px',
                boxShadow: isDark ? '0 8px 32px rgba(0,0,0,0.3)' : '0 8px 32px rgba(0,0,0,0.08)',
                padding: '8px 14px',
                fontSize: '12px',
              }}
              itemStyle={{ color: isDark ? '#e8c06a' : '#8a6018' }}
            />
            <Legend 
              wrapperStyle={{ 
                fontSize: '11px', 
                paddingTop: '12px',
                color: isDark ? '#a1a1aa' : '#5c5549',
              }} 
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
