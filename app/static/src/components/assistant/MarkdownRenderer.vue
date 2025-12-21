<template>
  <div class="markdown-content" v-html="renderedHtml"></div>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { marked } from "marked";
import DOMPurify from "dompurify";
import hljs from "highlight.js";

interface Props {
  content: string;
}

const props = defineProps<Props>();

// Configure marked options
marked.setOptions({
  breaks: true,
  gfm: true,
});

// Set up highlight.js for code blocks
marked.setOptions({
  async: false,
});

const renderer = new marked.Renderer();
renderer.code = ({ text, lang = "plaintext" }: { text: string; lang?: string }) => {
  let highlightedCode = text;
  if (lang && ["js", "javascript", "python", "py", "json", "html", "css", "bash"].includes(lang)) {
    try {
      highlightedCode = hljs.highlight(text, { language: lang, ignoreIllegals: true }).value;
    } catch {
      highlightedCode = hljs.highlight(text, { language: "plaintext" }).value;
    }
  }
  return `<pre><code class="hljs language-${lang}">${highlightedCode}</code></pre>`;
};

marked.setOptions({ renderer });

const renderedHtml = computed(() => {
  try {
    // marked.parse with async: false returns string synchronously
    const html = marked.parse(props.content, { async: false }) as string;
    // Sanitize HTML to prevent XSS
    return DOMPurify.sanitize(html, {
      ALLOWED_TAGS: [
        "p",
        "br",
        "strong",
        "b",
        "em",
        "i",
        "u",
        "code",
        "pre",
        "blockquote",
        "ol",
        "ul",
        "li",
        "a",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "span",
      ],
      ALLOWED_ATTR: ["href", "target", "rel", "class"],
      ALLOW_DATA_ATTR: false,
    });
  } catch {
    return DOMPurify.sanitize(props.content);
  }
});
</script>

<style scoped>
.markdown-content {
  word-wrap: break-word;
  overflow-wrap: break-word;
}

.markdown-content :deep(p) {
  margin-bottom: 0.75rem;
  line-height: 1.6;
}

.markdown-content :deep(p:last-child) {
  margin-bottom: 0;
}

.markdown-content :deep(h1),
.markdown-content :deep(h2),
.markdown-content :deep(h3),
.markdown-content :deep(h4),
.markdown-content :deep(h5),
.markdown-content :deep(h6) {
  margin-top: 1rem;
  margin-bottom: 0.5rem;
  font-weight: 600;
  line-height: 1.3;
}

.markdown-content :deep(h1) {
  font-size: 1.875rem;
}

.markdown-content :deep(h2) {
  font-size: 1.5rem;
}

.markdown-content :deep(h3) {
  font-size: 1.25rem;
}

.markdown-content :deep(h4),
.markdown-content :deep(h5),
.markdown-content :deep(h6) {
  font-size: 1rem;
}

/* Inline code */
.markdown-content :deep(code) {
  background-color: rgba(0, 0, 0, 0.05);
  padding: 0.125rem 0.375rem;
  border-radius: 0.25rem;
  font-size: 0.9em;
  font-family: "Monaco", "Menlo", "Ubuntu Mono", monospace;
}

.dark .markdown-content :deep(code) {
  background-color: rgba(255, 255, 255, 0.1);
}

/* Code block styling */
.markdown-content :deep(pre) {
  background-color: #1e293b;
  border-radius: 0.5rem;
  padding: 1rem;
  overflow-x: auto;
  margin: 0.75rem 0;
  line-height: 1.5;
}

.markdown-content :deep(pre code) {
  background-color: transparent;
  padding: 0;
  font-size: 0.875rem;
  color: #e2e8f0;
}

/* List styling */
.markdown-content :deep(ul),
.markdown-content :deep(ol) {
  margin-bottom: 1rem;
  padding-left: 1.5rem;
}

.markdown-content :deep(li) {
  margin-bottom: 0.25rem;
}

/* Blockquote styling */
.markdown-content :deep(blockquote) {
  border-left: 4px solid #f59e0b;
  padding-left: 1rem;
  margin: 1rem 0;
  color: #666;
  font-style: italic;
}

.dark .markdown-content :deep(blockquote) {
  color: #a3a3a3;
}

/* Link styling */
.markdown-content :deep(a) {
  color: #3b82f6;
  text-decoration: underline;
}

.markdown-content :deep(a:hover) {
  color: #1d4ed8;
}

.dark .markdown-content :deep(a) {
  color: #60a5fa;
}

.dark .markdown-content :deep(a:hover) {
  color: #93c5fd;
}

/* Strong and emphasis */
.markdown-content :deep(strong),
.markdown-content :deep(b) {
  font-weight: 700;
}

.markdown-content :deep(em),
.markdown-content :deep(i) {
  font-style: italic;
}
</style>
