import React, { useState } from 'react';
import { Smartphone, Download, CheckCircle, AlertCircle, FileText, Terminal, Layers, Search } from 'lucide-react';
import { motion } from 'motion/react';

const PoshanExportToolLanding = () => {
  const [activeTab, setActiveTab] = useState('overview');

  const features = [
    { icon: <Smartphone className="w-5 h-5" />, title: "ADB Automation", desc: "Automated screen capture, tapping, and scrolling via Android Debug Bridge with configurable coordinates." },
    { icon: <Search className="w-5 h-5" />, title: "Ultra OCR", desc: "Advanced pre-processing (dilation, 3x upscaling, dictionary-free) for flawless Hindi/English extraction." },
    { icon: <Layers className="w-5 h-5" />, title: "Smart Parsing", desc: "Heuristic-based extraction for Name, Mother's Name, DOB, Gender, Mobile, Height, and Weight." },
    { icon: <FileText className="w-5 h-5" />, title: "Excel Export", desc: "Structured data export to .xlsx format with automatic timestamping." },
  ];

  return (
    <div className="min-h-screen bg-[#F5F5F0] text-[#141414] font-sans selection:bg-[#5A5A40] selection:text-white">
      {/* Header */}
      <header className="border-b border-[#141414]/10 bg-white/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-[#141414] rounded-xl flex items-center justify-center text-white">
              <Layers className="w-6 h-6" />
            </div>
            <h1 className="text-xl font-bold tracking-tight">Poshan Export Tool</h1>
          </div>
          <nav className="hidden md:flex items-center gap-8 text-sm font-medium opacity-70">
            <button onClick={() => setActiveTab('overview')} className={`hover:opacity-100 transition-opacity ${activeTab === 'overview' ? 'opacity-100 underline underline-offset-8' : ''}`}>Overview</button>
            <button onClick={() => setActiveTab('setup')} className={`hover:opacity-100 transition-opacity ${activeTab === 'setup' ? 'opacity-100 underline underline-offset-8' : ''}`}>Setup Guide</button>
            <button onClick={() => setActiveTab('code')} className={`hover:opacity-100 transition-opacity ${activeTab === 'code' ? 'opacity-100 underline underline-offset-8' : ''}`}>Source Code</button>
          </nav>
          <a 
            href="/poshan_export_tool.py" 
            download 
            className="bg-[#5A5A40] text-white px-5 py-2.5 rounded-full text-sm font-medium hover:bg-[#4A4A30] transition-colors flex items-center gap-2"
          >
            <Download className="w-4 h-4" />
            Download Script
          </a>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-12">
        {activeTab === 'overview' && (
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="grid lg:grid-cols-2 gap-16 items-center"
          >
            <div>
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#5A5A40]/10 text-[#5A5A40] text-xs font-bold uppercase tracking-wider mb-6">
                <CheckCircle className="w-3 h-3" />
                Production Ready
              </div>
              <h2 className="text-6xl font-serif italic leading-tight mb-8">
                Automate your <br />
                <span className="not-italic font-sans font-bold">Data Extraction</span>
              </h2>
              <p className="text-lg opacity-70 mb-10 leading-relaxed max-w-lg">
                A specialized desktop utility designed to bridge the gap between mobile data and structured analysis. 
                Extract child health records from Android applications with zero manual entry.
              </p>
              
              <div className="grid sm:grid-cols-2 gap-6">
                {features.map((f, i) => (
                  <div key={i} className="p-6 bg-white rounded-3xl border border-[#141414]/5 shadow-sm">
                    <div className="w-10 h-10 bg-[#F5F5F0] rounded-xl flex items-center justify-center mb-4 text-[#5A5A40]">
                      {f.icon}
                    </div>
                    <h3 className="font-bold mb-2">{f.title}</h3>
                    <p className="text-sm opacity-60 leading-relaxed">{f.desc}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="relative">
              <div className="aspect-square bg-[#141414] rounded-[40px] p-8 shadow-2xl relative overflow-hidden">
                {/* Simulated GUI */}
                <div className="bg-[#E6E6E6] w-full h-full rounded-2xl p-6 flex flex-col font-sans">
                  <div className="flex items-center justify-between mb-8">
                    <h4 className="font-bold text-[#141414]">Poshan Export Tool</h4>
                    <div className="flex gap-1.5">
                      <div className="w-3 h-3 rounded-full bg-red-400"></div>
                      <div className="w-3 h-3 rounded-full bg-yellow-400"></div>
                      <div className="w-3 h-3 rounded-full bg-green-400"></div>
                    </div>
                  </div>
                  
                  <div className="bg-white rounded-xl p-4 border border-black/5 mb-4">
                    <div className="text-[10px] uppercase tracking-widest opacity-40 mb-1">Device Status</div>
                    <div className="flex items-center gap-2 text-green-600 font-bold text-sm">
                      <div className="w-2 h-2 rounded-full bg-green-600 animate-pulse"></div>
                      Connected: SM-G991B
                    </div>
                  </div>

                  <div className="bg-white rounded-xl p-4 border border-black/5 mb-4">
                    <div className="text-[10px] uppercase tracking-widest opacity-40 mb-2">Settings</div>
                    <div className="flex flex-col gap-3">
                      <div>
                        <div className="text-[8px] opacity-60 mb-1">OCR Language</div>
                        <div className="flex gap-2">
                          <div className="px-2 py-0.5 rounded bg-[#5A5A40]/10 text-[#5A5A40] text-[8px] font-bold border border-[#5A5A40]/20">English+Hindi</div>
                          <div className="px-2 py-0.5 rounded bg-gray-50 text-gray-400 text-[8px] border border-black/5">English</div>
                          <div className="px-2 py-0.5 rounded bg-gray-50 text-gray-400 text-[8px] border border-black/5">Hindi</div>
                        </div>
                      </div>
                      <div>
                        <div className="text-[8px] opacity-60 mb-1">Scroll Anchor Region (Y)</div>
                        <div className="flex gap-2 text-[10px] font-mono mb-2">
                          <span className="bg-gray-100 px-1 rounded">Start: 300</span>
                          <span className="bg-gray-100 px-1 rounded">End: 1800</span>
                        </div>
                        <div className="w-full bg-gray-50 border border-black/5 py-1 rounded text-[8px] text-center font-bold opacity-60">Save Settings</div>
                      </div>
                    </div>
                  </div>

                  <div className="flex gap-3 mb-6">
                    <div className="flex-1 bg-white border border-black/10 py-3 rounded-lg text-center text-xs font-bold shadow-sm">Check Device</div>
                    <div className="flex-1 bg-[#5A5A40] text-white py-3 rounded-lg text-center text-xs font-bold shadow-md flex items-center justify-center gap-2">
                      <div className="w-2.5 h-2.5 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                      Start Export
                    </div>
                  </div>

                  <div className="flex-1 bg-[#151619] rounded-xl p-4 font-mono text-[10px] text-green-400 overflow-hidden">
                    <div>[10:22:04] Starting export...</div>
                    <div>[10:22:06] Capturing screen...</div>
                    <div>[10:22:09] OCR: Extracted 12.4kg, 95cm, 9876543210</div>
                    <div>[10:22:12] Record saved: Aryan Kumar</div>
                    <div className="animate-pulse">_</div>
                  </div>
                </div>
                
                {/* Decorative Elements */}
                <div className="absolute -bottom-10 -right-10 w-40 h-40 bg-[#5A5A40] rounded-full blur-3xl opacity-20"></div>
                <div className="absolute -top-10 -left-10 w-40 h-40 bg-[#5A5A40] rounded-full blur-3xl opacity-20"></div>
              </div>
            </div>
          </motion.div>
        )}

        {activeTab === 'setup' && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="max-w-3xl mx-auto"
          >
            <h2 className="text-4xl font-serif italic mb-12">Setup Instructions</h2>
            <div className="space-y-12">
              <section className="relative pl-12 border-l border-[#141414]/10">
                <div className="absolute left-[-9px] top-0 w-4 h-4 rounded-full bg-[#5A5A40] border-4 border-[#F5F5F0]"></div>
                <h3 className="text-xl font-bold mb-4">1. Environment Setup</h3>
                <p className="opacity-70 mb-4">Install Python 3.x and the required automation libraries.</p>
                <div className="bg-[#141414] text-white p-4 rounded-xl font-mono text-sm">
                  pip install pandas openpyxl Pillow pytesseract
                </div>
              </section>

              <section className="relative pl-12 border-l border-[#141414]/10">
                <div className="absolute left-[-9px] top-0 w-4 h-4 rounded-full bg-[#5A5A40] border-4 border-[#F5F5F0]"></div>
                <h3 className="text-xl font-bold mb-4">2. External Dependencies</h3>
                <ul className="space-y-4 opacity-70">
                  <li className="flex gap-3">
                    <Terminal className="w-5 h-5 shrink-0" />
                    <span><strong>ADB:</strong> Download Platform-Tools and add to PATH. Enable USB Debugging on your device.</span>
                  </li>
                  <li className="flex gap-3">
                    <Layers className="w-5 h-5 shrink-0" />
                    <span><strong>Tesseract:</strong> Install Tesseract OCR with Hindi language support.</span>
                  </li>
                </ul>
              </section>

              <section className="relative pl-12 border-l border-[#141414]/10">
                <div className="absolute left-[-9px] top-0 w-4 h-4 rounded-full bg-[#5A5A40] border-4 border-[#F5F5F0]"></div>
                <h3 className="text-xl font-bold mb-4">3. Execution</h3>
                <p className="opacity-70 mb-4">Run the script and let the automation handle the heavy lifting.</p>
                <div className="bg-[#141414] text-white p-4 rounded-xl font-mono text-sm">
                  python poshan_export_tool.py
                </div>
              </section>
            </div>
          </motion.div>
        )}

        {activeTab === 'code' && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="bg-[#141414] rounded-3xl p-8 shadow-2xl"
          >
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-2">
                <FileText className="w-5 h-5 text-[#5A5A40]" />
                <span className="text-white font-mono text-sm">poshan_export_tool.py</span>
              </div>
              <a href="/poshan_export_tool.py" download className="text-[#5A5A40] hover:text-white text-xs font-bold flex items-center gap-1 transition-colors">
                <Download className="w-3 h-3" />
                DOWNLOAD
              </a>
            </div>
            <div className="max-h-[600px] overflow-y-auto font-mono text-xs text-gray-400 custom-scrollbar">
              <pre className="p-4">
{`import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import time
import re
import hashlib
from datetime import datetime
import pandas as pd
from PIL import Image
import pytesseract

class PoshanExportTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Poshan Export Tool")
        # ... (full source code available in download)`}
              </pre>
            </div>
          </motion.div>
        )}
      </main>

      <footer className="border-t border-[#141414]/5 py-12 mt-20">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-6 opacity-40 text-xs">
          <p>© 2026 Poshan Export Tool. Built for automated health data extraction.</p>
          <div className="flex gap-8">
            <span>ADB v34.0.4</span>
            <span>Tesseract v5.3.0</span>
            <span>Python v3.11</span>
          </div>
        </div>
      </footer>

      <style>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 8px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: #1a1a1a;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: #333;
          border-radius: 4px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: #444;
        }
      `}</style>
    </div>
  );
};

export default function App() {
  return <PoshanExportToolLanding />;
}
