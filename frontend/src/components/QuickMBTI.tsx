import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, CheckCircle } from 'lucide-react';

interface QuickMBTIProps {
  onComplete: (mbti: string) => void;
  onClose: () => void;
}

const QuickMBTI: React.FC<QuickMBTIProps> = ({ onComplete, onClose }) => {
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});

  const questions = [
    { id: 'E/I', q: 'How do you prefer to recharge?', options: { E: 'Talking with friends', I: 'Spending time alone' } },
    { id: 'S/N', q: 'How do you process information?', options: { S: 'Based on facts', N: 'Based on intuition' } },
    { id: 'T/F', q: 'How do you make decisions?', options: { T: 'Logical reasoning', F: 'Personal feelings' } },
    { id: 'J/P', q: 'How do you handle tasks?', options: { J: 'Structured plan', P: 'Go with the flow' } },
  ];

  const handleAnswer = (val: string) => {
    const newAnswers = { ...answers, [questions[step].id]: val };
    setAnswers(newAnswers);
    if (step < questions.length - 1) {
      setStep(step + 1);
    } else {
      // Calculate final MBTI
      const result = Object.values(newAnswers).join('');
      onComplete(result);
    }
  };

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md">
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        className="bg-slate-900 border-2 border-k-purple/30 rounded-3xl p-8 max-w-md w-full relative overflow-hidden shadow-2xl"
      >
        <motion.button 
          whileHover={{ rotate: 90 }}
          whileTap={{ scale: 0.9 }}
          onClick={onClose} 
          className="absolute top-4 right-4 text-slate-500 hover:text-white transition-colors"
        >
          <X className="h-6 w-6" />
        </motion.button>

        <div className="mb-6">
          <div className="h-1 w-full bg-slate-800 rounded-full mb-4 overflow-hidden">
            <motion.div
              className="h-full bg-gradient-to-r from-k-purple to-k-blue rounded-full"
              initial={{ width: 0 }}
              animate={{ width: `${((step + 1) / questions.length) * 100}%` }}
            />
          </div>
          <p className="text-k-purple font-bold text-sm tracking-widest uppercase">
            Step {step + 1} of {questions.length}
          </p>
        </div>

        <AnimatePresence mode="wait">
          <motion.div
            key={step}
            initial={{ x: 20, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: -20, opacity: 0 }}
            className="space-y-8"
          >
            <h3 className="text-2xl font-bold leading-tight">{questions[step].q}</h3>
            
            <div className="grid gap-4">
              {Object.entries(questions[step].options).map(([key, label]) => (
                <motion.button
                  key={key}
                  whileHover={{ scale: 1.02, x: 5 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => handleAnswer(key)}
                  className="w-full text-left p-6 bg-slate-800/50 border-2 border-slate-700 rounded-2xl hover:border-k-purple hover:bg-k-purple/5 transition-all group flex justify-between items-center"
                >
                  <span className="text-lg font-medium">{label}</span>
                  <CheckCircle className="h-5 w-5 text-k-purple opacity-0 group-hover:opacity-100 transition-opacity" />
                </motion.button>
              ))}
            </div>
          </motion.div>
        </AnimatePresence>
      </motion.div>
    </div>
  );
};

export default QuickMBTI;
