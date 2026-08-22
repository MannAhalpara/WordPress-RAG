<?php
/**
 * Plugin Name: WordPress Knowledge Assistant (Local RAG)
 * Plugin URI:  http://wordpress-rag.local
 * Description: AI Knowledge Assistant chat interface shortcode [wp_rag_assistant] powered by local RAG FastAPI.
 * Version:     1.0.0
 * Author:      DeepMind Antigravity Team
 */

if (!defined('ABSPATH')) {
    exit; // Exit if accessed directly
}

function wp_rag_assistant_shortcode($atts) {
    $atts = shortcode_atts(array(
        'api_url' => 'http://127.0.0.1:8000/ask',
    ), $atts, 'wp_rag_assistant');

    $api_url = esc_url($atts['api_url']);

    ob_start();
    ?>
    <div id="wp-rag-chat-container" style="max-width: 650px; margin: 20px 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; border: 1px solid #dcdcdc; border-radius: 8px; padding: 20px; background: #ffffff; box-shadow: 0 2px 6px rgba(0,0,0,0.05);">
        <h3 style="margin-top: 0; color: #1a237e; border-bottom: 2px solid #e8eaf6; padding-bottom: 10px;">WordPress Knowledge Assistant</h3>
        
        <div style="margin-bottom: 15px;">
            <label for="wp-rag-question-input" style="display: block; font-weight: 600; margin-bottom: 6px; color: #333;">Ask a Question:</label>
            <textarea id="wp-rag-question-input" rows="3" style="width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 4px; font-size: 14px; box-sizing: border-box;" placeholder="e.g. What is the warranty on the UltraBlend 3000?"></textarea>
        </div>

        <button id="wp-rag-submit-btn" style="background-color: #1976d2; color: #ffffff; border: none; padding: 10px 20px; font-size: 14px; font-weight: 600; border-radius: 4px; cursor: pointer; transition: background 0.2s;">
            Ask Assistant
        </button>

        <div id="wp-rag-loading" style="display: none; margin-top: 15px; font-style: italic; color: #666;">
            Searching knowledge base and generating answer...
        </div>

        <div id="wp-rag-error" style="display: none; margin-top: 15px; padding: 10px; background: #ffebee; color: #c62828; border-radius: 4px; border: 1px solid #ffcdd2;"></div>

        <div id="wp-rag-result" style="display: none; margin-top: 20px; padding-top: 15px; border-top: 1px solid #e0e0e0;">
            <h4 style="margin: 0 0 10px 0; color: #2e7d32;">Answer:</h4>
            <div id="wp-rag-answer-text" style="font-size: 14.5px; line-height: 1.5; color: #212121; white-space: pre-wrap;"></div>

            <div id="wp-rag-sources-box" style="margin-top: 15px; background: #f5f5f5; padding: 10px 14px; border-radius: 4px;">
                <h5 style="margin: 0 0 6px 0; color: #424242; font-size: 13px;">Sources:</h5>
                <ul id="wp-rag-sources-list" style="margin: 0; padding-left: 20px; font-size: 13px; color: #1565c0;"></ul>
            </div>
        </div>
    </div>

    <script>
    document.addEventListener('DOMContentLoaded', function() {
        const btn = document.getElementById('wp-rag-submit-btn');
        const input = document.getElementById('wp-rag-question-input');
        const loading = document.getElementById('wp-rag-loading');
        const errorBox = document.getElementById('wp-rag-error');
        const resultBox = document.getElementById('wp-rag-result');
        const answerText = document.getElementById('wp-rag-answer-text');
        const sourcesBox = document.getElementById('wp-rag-sources-box');
        const sourcesList = document.getElementById('wp-rag-sources-list');

        const apiUrl = '<?php echo $api_url; ?>';

        btn.addEventListener('click', function() {
            const question = input.value.trim();
            if (!question) {
                errorBox.textContent = 'Please enter a valid question.';
                errorBox.style.display = 'block';
                return;
            }

            errorBox.style.display = 'none';
            resultBox.style.display = 'none';
            loading.style.display = 'block';
            btn.disabled = true;

            fetch(apiUrl, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question: question })
            })
            .then(response => {
                if (!response.ok) {
                    return response.json().then(err => { throw new Error(err.detail || 'API Request Failed'); });
                }
                return response.json();
            })
            .then(data => {
                loading.style.display = 'none';
                btn.disabled = false;

                answerText.textContent = data.answer;

                sourcesList.innerHTML = '';
                if (data.sources && data.sources.length > 0) {
                    data.sources.forEach(src => {
                        const li = document.createElement('li');
                        const a = document.createElement('a');
                        a.href = src.url;
                        a.target = '_blank';
                        a.textContent = src.title;
                        li.appendChild(a);
                        sourcesList.appendChild(li);
                    });
                    sourcesBox.style.display = 'block';
                } else {
                    sourcesBox.style.display = 'none';
                }

                resultBox.style.display = 'block';
            })
            .catch(err => {
                loading.style.display = 'none';
                btn.disabled = false;
                errorBox.textContent = 'Error: ' + err.message;
                errorBox.style.display = 'block';
            });
        });
    });
    </script>
    <?php
    return ob_get_clean();
}

add_shortcode('wp_rag_assistant', 'wp_rag_assistant_shortcode');
