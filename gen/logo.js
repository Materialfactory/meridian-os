// The logo: an M in one round stroke, its legs bent like the meridians of a globe, and a dot below the middle. On a grid of 48.
const M='M8.400 41.200Q1.700 24 8.400 6.800L24 27.300 39.600 6.800Q46.300 24 39.600 41.200';
const BLUE='#4272d2',WHITE='#ffffff',DOT='#89afee';
exports.COLORS=['#35cff5','#3b82f6','#2650d0']; // the three dots of the boot screen
// white on dark backgrounds, blue on light ones
exports.mark=(dark)=>`<path d="${M}" fill="none" stroke="${dark?WHITE:BLUE}" stroke-width="6.400" stroke-linecap="round" stroke-linejoin="round"/><circle cx="24" cy="40.200" r="4" fill="${DOT}"/>`;
