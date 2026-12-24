#!/usr/bin/env node

/**
 * Course Content Extraction Tool
 * Extracts all lessons from Educative.io course using Playwright
 */

const fs = require('fs');
const path = require('path');

const OUTPUT_DIR = '/Users/manas/sandbox/agentic_design/course_content_v3';

// Create output directory
if (!fs.existsSync(OUTPUT_DIR)) {
  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
}

console.log('📚 Course Content Extraction Tool');
console.log('==================================');
console.log(`Output directory: ${OUTPUT_DIR}\n`);

// Lessons to extract - organized by module
const lessons = [
  // Module 5: Applying Agentic Design Principles
  {
    id: 'mod5-lesson1',
    module: 5,
    title: 'Thought Exercise: Design a Smart Parking Agent System',
    url: 'https://www.educative.io/courses/agentic-ai-systems/thought-exercise-design-a-smart-parking-agent-system'
  },
  
  // Module 6: ChainBuddy LLM Pipelines
  {
    id: 'mod6-lesson1',
    module: 6,
    title: 'Introduction to ChainBuddy and the "Blank Page Problem"',
    url: 'https://www.educative.io/courses/agentic-ai-systems/chainbuddy-and-the-blank-page-problem'
  },
];

console.log(`📖 Lessons Catalog:`);
lessons.forEach((lesson, idx) => {
  console.log(`${idx + 1}. Module ${lesson.module}: ${lesson.title}`);
});

console.log(`\n✓ Catalog created with ${lessons.length} lessons`);
console.log('Ready to extract content from your Chrome browser.');
console.log('\nNext: Use Computer Use API to navigate and extract content from each lesson.');

