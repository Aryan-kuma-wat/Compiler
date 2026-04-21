document.addEventListener('DOMContentLoaded', () => {
    const btnCompile = document.getElementById('btnCompile');
    const btnLoadExample = document.getElementById('btnLoadExample');
    const codeEditor = document.getElementById('codeEditor');
    const errorBanner = document.getElementById('errorBanner');
    
    // Tab switching logic
    const tabs = document.querySelectorAll('.tab-btn');
    const contents = document.querySelectorAll('.tab-content');
    
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            contents.forEach(c => c.classList.remove('active'));
            
            tab.classList.add('active');
            document.getElementById(tab.dataset.target).classList.add('active');
        });
    });

    // Load examples
    const examples = [
        `# FinScript Web Example
int count = 0;
while (count < 3) {
    if (count == 1) {
        print(99);
    } else {
        print(count);
    }
    count = count + 1;
}
`,
        `# Fibonacci Sequence Example
int a = 0;
int b = 1;
int i = 0;
while (i < 10) {
    print(a);
    int temp = a + b;
    a = b;
    b = temp;
    i = i + 1;
}
`,
        `# Conditionals Example
int x = 42;
int y = 10;
if (x > y) {
    print(x);
} else {
    print(y);
}
`
    ];
    let currentExampleIndex = 0;

    btnLoadExample.addEventListener('click', () => {
        codeEditor.value = examples[currentExampleIndex];
        currentExampleIndex = (currentExampleIndex + 1) % examples.length;
    });

    // Compile Code
    btnCompile.addEventListener('click', async () => {
        const code = codeEditor.value.trim();
        if (!code) return;

        btnCompile.textContent = "⌛ Compiling...";
        btnCompile.disabled = true;
        errorBanner.classList.add('hidden');
        errorBanner.textContent = "";

        try {
            const response = await fetch('/compile', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code })
            });

            const data = await response.json();

            // Populate Tokens
            const tokensDiv = document.getElementById('viewTokens');
            tokensDiv.innerHTML = "";
            if (data.tokens && data.tokens.length > 0) {
                data.tokens.forEach(tok => {
                    const span = document.createElement('span');
                    span.className = 'token-badge';
                    span.innerHTML = `${tok.type} <span class="token-val">${tok.value}</span>`;
                    tokensDiv.appendChild(span);
                });
            } else {
                tokensDiv.textContent = "No tokens parsed.";
            }

            // Populate AST
            document.getElementById('viewAst').textContent = data.ast || "No AST generated.";

            // Populate IR
            document.getElementById('viewIr').textContent = data.ir || "No IR generated.";

            // Populate Output
            document.getElementById('viewOutput').textContent = data.output || "No output.";

            // Handle Errors
            if (data.errors) {
                errorBanner.textContent = data.errors;
                errorBanner.classList.remove('hidden');
            } else if (!response.ok) {
                errorBanner.textContent = "Server Error (See console).";
                errorBanner.classList.remove('hidden');
            } else {
                // Auto-switch to Output tab if successful
                document.querySelector('[data-target="tab-output"]').click();
            }

        } catch (err) {
            console.error(err);
            errorBanner.textContent = "Network error connecting to Flask compiler backend.";
            errorBanner.classList.remove('hidden');
        } finally {
            btnCompile.textContent = "▶ Compile & Run";
            btnCompile.disabled = false;
        }
    });

    // Support Tab key in editor
    codeEditor.addEventListener('keydown', function(e) {
        if (e.key === 'Tab') {
            e.preventDefault();
            const start = this.selectionStart;
            const end = this.selectionEnd;
            this.value = this.value.substring(0, start) + "    " + this.value.substring(end);
            this.selectionStart = this.selectionEnd = start + 4;
        }
    });
});
