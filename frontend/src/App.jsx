import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import RealityTree from './components/RealityTree';

function LandingPage() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-stranger-black relative overflow-hidden crt">
      {/* Background Ambience */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-red-900/20 via-black to-black opacity-80 z-0"></div>
      <div className="absolute inset-0 bg-upside-down opacity-10 animate-pulse-slow z-0"></div>

      {/* Floating Particles (Simulated with simple divs for now) */}
      <div className="absolute top-1/4 left-1/4 w-2 h-2 bg-gray-500 rounded-full animate-float opacity-50 z-0"></div>
      <div className="absolute top-3/4 left-2/3 w-1 h-1 bg-red-500 rounded-full animate-float opacity-50 delay-1000 z-0"></div>
      <div className="absolute top-1/2 left-1/3 w-1.5 h-1.5 bg-gray-400 rounded-full animate-float opacity-30 delay-2000 z-0"></div>

      {/* Title */}
      <motion.div
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 2, ease: "easeInOut" }}
        className="z-10 text-center relative"
      >
        <h1 className="stranger-title text-6xl md:text-9xl text-transparent bg-clip-text bg-gradient-to-b from-red-600 to-red-900 text-glow stroke-red-500 mb-8 animate-flicker">
          CAREER GUIDANCE
        </h1>
        <p className="text-xl md:text-2xl text-red-500 font-retro tracking-widest text-glow uppercase">
          Enter the Upside Down of Your Future
        </p>
      </motion.div>

      {/* Start Button */}
      <motion.div
        className="mt-12 z-10"
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
      >
        <Link to="/dashboard">
          <button className="px-8 py-3 bg-transparent border-2 border-red-600 text-red-500 font-bold tracking-wider hover:bg-red-600 hover:text-black transition-all duration-300 shadow-[0_0_15px_rgba(231,29,54,0.5)] hover:shadow-[0_0_30px_rgba(231,29,54,0.8)] font-retro text-xl">
            BEGIN JOURNEY
          </button>
        </Link>
      </motion.div>

      {/* Footer disclaimer */}
      <div className="absolute bottom-4 text-gray-600 font-mono text-xs z-10 opacity-50">
        SYSTEM VERSION: 1983.11.06 // HAWKINS LAB
      </div>
    </div>
  );
}

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/dashboard" element={<RealityTree />} />
      </Routes>
    </Router>
  );
}

export default App;
