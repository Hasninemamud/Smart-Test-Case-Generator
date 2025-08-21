// app/demo_samples/string_utils.js
function capitalize(word) {
  if (typeof word !== 'string') throw new TypeError('word must be a string');
  if (word.length === 0) return word;
  return word[0].toUpperCase() + word.slice(1);
}
