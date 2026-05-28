/**
 * Handwriting Comparator - Frontend Dashboard Controller
 */

document.addEventListener('DOMContentLoaded', () => {
    // DOM Cache
    const el = {
        useSpacy: document.getElementById('use-spacy'),
        ocrSlider: document.getElementById('ocr-threshold'),
        ocrVal: document.getElementById('ocr-val'),
        semSlider: document.getElementById('semantic-threshold'),
        semVal: document.getElementById('sem-val'),
        
        teacherInput: document.getElementById('teacher-file'),
        studentInput: document.getElementById('student-file'),
        teacherDropzone: document.getElementById('teacher-dropzone'),
        studentDropzone: document.getElementById('student-dropzone'),
        
        teacherPreviewCont: document.getElementById('teacher-preview-container'),
        studentPreviewCont: document.getElementById('student-preview-container'),
        teacherPreview: document.getElementById('teacher-preview'),
        studentPreview: document.getElementById('student-preview'),
        removeTeacherBtn: document.getElementById('remove-teacher'),
        removeStudentBtn: document.getElementById('remove-student'),
        
        compareBtn: document.getElementById('compare-btn'),
        
        emptyState: document.getElementById('empty-state'),
        loaderCont: document.getElementById('loader-container'),
        loaderMsg: document.getElementById('loader-message'),
        workspaceCont: document.getElementById('workspace-layout'),
        
        // Metrics elements
        similarityRing: document.getElementById('similarity-ring'),
        similarityVal: document.getElementById('similarity-value'),
        similarityStatus: document.getElementById('similarity-status'),
        matchRing: document.getElementById('match-ring'),
        matchVal: document.getElementById('match-value'),
        matchStats: document.getElementById('match-stats'),
        mathIcon: document.getElementById('math-status-icon'),
        mathText: document.getElementById('math-status-text'),
        mathDesc: document.getElementById('math-status-desc'),
        
        // Tab panels
        annotatedImg: document.getElementById('annotated-student-img'),
        tokenTableBody: document.getElementById('token-table-body'),
        mathTeacherExpr: document.getElementById('math-teacher-expr'),
        mathStudentExpr: document.getElementById('math-student-expr'),
        mathFeedbackCont: document.getElementById('math-feedback-container'),
        mathFeedbackTitle: document.getElementById('math-feedback-title'),
        mathFeedbackBody: document.getElementById('math-feedback-body'),
        
        // Export Actions
        downloadJsonBtn: document.getElementById('download-json-btn'),
        downloadImgBtn: document.getElementById('download-img-btn'),
    };

    // State Variables
    let teacherFile = null;
    let studentFile = null;
    let comparisonResult = null;
    let loaderInterval = null;

    // SVG Gauges constants
    const RADIUS = 48;
    const CIRCUMFERENCE = 2 * Math.PI * RADIUS;

    // Initialize SVG circles
    [el.similarityRing, el.matchRing].forEach(ring => {
        if (ring) {
            ring.style.strokeDasharray = `${CIRCUMFERENCE} ${CIRCUMFERENCE}`;
            ring.style.strokeDashoffset = CIRCUMFERENCE;
        }
    });

    // 1. Slider Events
    el.ocrSlider.addEventListener('input', (e) => {
        el.ocrVal.textContent = parseFloat(e.target.value).toFixed(2);
    });

    el.semSlider.addEventListener('input', (e) => {
        el.semVal.textContent = parseFloat(e.target.value).toFixed(2);
    });

    // 2. Setup Drag and Drop Zones
    const setupDropzone = (dropzone, inputEl, onFileSelect) => {
        ['dragenter', 'dragover'].forEach(eventName => {
            dropzone.addEventListener(eventName, (e) => {
                e.preventDefault();
                dropzone.classList.add('dragover');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropzone.addEventListener(eventName, (e) => {
                e.preventDefault();
                dropzone.classList.remove('dragover');
            }, false);
        });

        dropzone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files.length > 0) {
                inputEl.files = files;
                onFileSelect(files[0]);
            }
        });

        inputEl.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                onFileSelect(e.target.files[0]);
            }
        });
    };

    const checkUploadStatus = () => {
        el.compareBtn.disabled = !(teacherFile && studentFile);
    };

    const renderPreview = (file, previewImg, container) => {
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImg.src = e.target.result;
            container.classList.remove('hidden');
        };
        reader.readAsDataURL(file);
    };

    // Setup Teacher Dropzone
    setupDropzone(el.teacherDropzone, el.teacherInput, (file) => {
        teacherFile = file;
        renderPreview(file, el.teacherPreview, el.teacherPreviewCont);
        checkUploadStatus();
    });

    // Setup Student Dropzone
    setupDropzone(el.studentDropzone, el.studentInput, (file) => {
        studentFile = file;
        renderPreview(file, el.studentPreview, el.studentPreviewCont);
        checkUploadStatus();
    });

    // Remove buttons
    el.removeTeacherBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        teacherFile = null;
        el.teacherInput.value = '';
        el.teacherPreviewCont.classList.add('hidden');
        el.teacherPreview.src = '';
        checkUploadStatus();
    });

    el.removeStudentBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        studentFile = null;
        el.studentInput.value = '';
        el.studentPreviewCont.classList.add('hidden');
        el.studentPreview.src = '';
        checkUploadStatus();
    });

    // 3. Tab Handling
    const setupTabs = () => {
        const tabs = document.querySelectorAll('.tab-btn');
        tabs.forEach(tab => {
            tab.addEventListener('click', () => {
                // Remove active classes
                document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
                document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
                
                // Add active state to clicked
                tab.classList.add('active');
                const targetPanel = tab.getAttribute('data-tab');
                document.getElementById(targetPanel).classList.add('active');
            });
        });
    };
    setupTabs();

    // 4. Loading States Animation
    const startLoaderCycling = () => {
        const messages = [
            "Initializing standard models...",
            "Loading Neural OCR engines...",
            "Processing handwritten strokes...",
            "Extracting LaTeX regions from sheets...",
            "Normalizing math statements...",
            "Evaluating symbolic math equations via SymPy...",
            "Calculating SentenceTransformer embedding similarity...",
            "Aligning token mismatch coordinates...",
            "Finalizing annotated visualizations..."
        ];
        let step = 0;
        el.loaderMsg.textContent = messages[0];
        
        loaderInterval = setInterval(() => {
            step = (step + 1) % messages.length;
            el.loaderMsg.textContent = messages[step];
        }, 1200);
    };

    const stopLoaderCycling = () => {
        if (loaderInterval) {
            clearInterval(loaderInterval);
            loaderInterval = null;
        }
    };

    // 5. Update Metrics Visual gauges
    const setGaugePercentage = (circle, valueOverlay, percentage) => {
        const offset = CIRCUMFERENCE - (percentage / 100) * CIRCUMFERENCE;
        circle.style.strokeDashoffset = offset;
        valueOverlay.textContent = `${Math.round(percentage)}%`;
    };

    // 6. Token Alignment filtering logic
    const setupTokenFilters = () => {
        const filterBtns = document.querySelectorAll('.filter-btn');
        filterBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                filterBtns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                
                const filter = btn.getAttribute('data-filter');
                const rows = el.tokenTableBody.querySelectorAll('tr');
                
                rows.forEach(row => {
                    if (filter === 'all' || row.getAttribute('data-op') === filter) {
                        row.classList.remove('hidden');
                    } else {
                        row.classList.add('hidden');
                    }
                });
            });
        });
    };
    setupTokenFilters();

    // 7. Render dynamic comparison tables
    const renderWorkspace = (data) => {
        // Reset tabs
        document.querySelectorAll('.tab-btn').forEach((btn, idx) => {
            if (idx === 0) btn.classList.add('active');
            else btn.classList.remove('active');
        });
        document.querySelectorAll('.tab-content').forEach((content, idx) => {
            if (idx === 0) content.classList.add('active');
            else content.classList.remove('active');
        });
        
        // Reset filters
        document.querySelectorAll('.filter-btn').forEach((btn, idx) => {
            if (idx === 0) btn.classList.add('active');
            else btn.classList.remove('active');
        });

        // Similarity Gauge
        const simPercent = data.semantic_similarity * 100;
        setGaugePercentage(el.similarityRing, el.similarityVal, simPercent);
        
        if (data.is_semantic_pass) {
            el.similarityStatus.textContent = "Matching Logic";
            el.similarityStatus.className = "status-badge pass";
        } else {
            el.similarityStatus.textContent = "Review Needed";
            el.similarityStatus.className = "status-badge fail";
        }

        // Token Match Gauge
        const matchPercent = data.token_match_rate * 100;
        setGaugePercentage(el.matchRing, el.matchVal, matchPercent);
        el.matchStats.textContent = `${data.token_stats.matches} of ${data.token_stats.total_teacher} reference elements`;

        // Math Equivalence Status
        if (data.math_equivalence) {
            const isEquiv = data.math_equivalence.is_equivalent;
            el.mathIcon.textContent = isEquiv ? "✅" : "❌";
            el.mathText.textContent = isEquiv ? "Equivalent" : "Not Equivalent";
            el.mathText.style.color = isEquiv ? "var(--success)" : "var(--danger)";
            el.mathDesc.textContent = isEquiv ? "Algebraically equivalent expression" : "Math validation mismatch";
            
            // Set up Math Tab
            el.mathTeacherExpr.textContent = data.math_equivalence.teacher_expr || "—";
            el.mathStudentExpr.textContent = data.math_equivalence.student_expr || "—";
            
            el.mathFeedbackCont.className = `math-feedback-box mt-6 ${isEquiv ? 'equivalent' : 'not-equivalent'}`;
            el.mathFeedbackTitle.textContent = isEquiv ? "Verification Successful" : "Math Discrepancy Found";
            el.mathFeedbackBody.textContent = isEquiv 
                ? "The student's answer sheet is symbolically equivalent to the teacher's model answer sheet. All variables, coefficients, and operations align perfectly."
                : (data.math_equivalence.error 
                    ? `SymPy Parser Error: ${data.math_equivalence.error}`
                    : "The student's equation resolves to a different symbolic value than the model answer key. Please review the mathematical rules and calculations.");
        } else {
            el.mathIcon.textContent = "❓";
            el.mathText.textContent = "N/A";
            el.mathText.style.color = "var(--text-muted)";
            el.mathDesc.textContent = "No mathematical regions detected";
            el.mathTeacherExpr.textContent = "No LaTeX formula parsed";
            el.mathStudentExpr.textContent = "No LaTeX formula parsed";
            el.mathFeedbackCont.className = "math-feedback-box mt-6";
            el.mathFeedbackTitle.textContent = "No LaTeX Formula Regions Extracted";
            el.mathFeedbackBody.textContent = "OCR was unable to detect mathematically rich boxes. Make sure equations are written clearly using standard symbolic expressions.";
        }

        // Render Annotated Student Image
        el.annotatedImg.src = data.annotated_image;

        // Render Token Table Diffs
        el.tokenTableBody.innerHTML = '';
        if (data.token_diffs && data.token_diffs.length > 0) {
            data.token_diffs.forEach(diff => {
                const tr = document.createElement('tr');
                tr.setAttribute('data-op', diff.operation);
                
                // Op Badge
                let badgeClass = 'badge-info';
                if (diff.operation === 'match') badgeClass = 'badge-match';
                else if (diff.operation === 'mismatch') badgeClass = 'badge-mismatch';
                else if (diff.operation === 'insertion') badgeClass = 'badge-insertion';
                else if (diff.operation === 'deletion') badgeClass = 'badge-deletion';

                tr.innerHTML = `
                    <td><span class="badge ${badgeClass}">${diff.operation}</span></td>
                    <td class="token-text font-mono">${diff.teacher_token || '—'}</td>
                    <td class="token-text font-mono">${diff.student_token || '—'}</td>
                `;
                el.tokenTableBody.appendChild(tr);
            });
        } else {
            el.tokenTableBody.innerHTML = `<tr><td colspan="3" class="text-center py-4">No text tokens aligned.</td></tr>`;
        }
    };

    // 8. Main API Compare Trigger
    el.compareBtn.addEventListener('click', async () => {
        if (!teacherFile || !studentFile) return;

        // Set Loading State UI
        el.compareBtn.disabled = true;
        el.emptyState.classList.add('hidden');
        el.workspaceCont.classList.add('hidden');
        el.loaderCont.classList.remove('hidden');
        startLoaderCycling();

        const formData = new FormData();
        formData.append('teacher_image', teacherFile);
        formData.append('student_image', studentFile);
        formData.append('use_spacy', el.useSpacy.checked);
        formData.append('ocr_threshold', parseFloat(el.ocrSlider.value));
        formData.append('semantic_threshold', parseFloat(el.semSlider.value));

        try {
            const response = await fetch('/api/compare', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.detail || "Server pipeline error");
            }

            const data = await response.json();
            
            if (data.success) {
                comparisonResult = data;
                renderWorkspace(data);
                
                // Show workspace
                el.loaderCont.classList.add('hidden');
                el.workspaceCont.classList.remove('hidden');
            } else {
                throw new Error(data.error || "An unknown engine error occurred");
            }

        } catch (error) {
            console.error(error);
            alert(`Pipeline Comparison Failure:\n${error.message}`);
            
            // Reset state
            el.loaderCont.classList.add('hidden');
            el.emptyState.classList.remove('hidden');
        } finally {
            stopLoaderCycling();
            el.compareBtn.disabled = false;
        }
    });

    // 9. Downloads Events
    el.downloadJsonBtn.addEventListener('click', () => {
        if (!comparisonResult) return;
        
        // Remove annotated_image field for lighter JSON download if requested, or keep it.
        // We will keep a duplicate and remove it to keep it clean.
        const cleanReport = { ...comparisonResult };
        delete cleanReport.annotated_image;

        const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(cleanReport, null, 2));
        const downloadAnchor = document.createElement('a');
        downloadAnchor.setAttribute("href", dataStr);
        downloadAnchor.setAttribute("download", "handwriting_comparison_report.json");
        document.body.appendChild(downloadAnchor);
        downloadAnchor.click();
        downloadAnchor.remove();
    });

    el.downloadImgBtn.addEventListener('click', () => {
        if (!comparisonResult || !comparisonResult.annotated_image) return;
        
        const downloadAnchor = document.createElement('a');
        downloadAnchor.setAttribute("href", comparisonResult.annotated_image);
        downloadAnchor.setAttribute("download", "annotated_student_submission.png");
        document.body.appendChild(downloadAnchor);
        downloadAnchor.click();
        downloadAnchor.remove();
    });

    // 10. Theme Toggle
    const themeToggleBtn = document.getElementById('theme-toggle');
    const applyTheme = (theme) => {
        document.documentElement.setAttribute('data-theme', theme);
        if (themeToggleBtn) themeToggleBtn.textContent = theme === 'dark' ? '☀️' : '🌙';
        localStorage.setItem('hc-theme', theme);
    };

    // Load saved theme
    const savedTheme = localStorage.getItem('hc-theme') || 'light';
    applyTheme(savedTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const current = document.documentElement.getAttribute('data-theme');
            applyTheme(current === 'dark' ? 'light' : 'dark');
        });
    }

    // 11. Shepherd.js Onboarding Tour (first visit only)
    if (typeof Shepherd !== 'undefined' && !localStorage.getItem('hc-tour-done')) {
        const tour = new Shepherd.Tour({
            useModalOverlay: true,
            defaultStepOptions: {
                cancelIcon: { enabled: true },
                classes: 'shepherd-theme-custom',
                scrollTo: { behavior: 'smooth', block: 'center' }
            }
        });

        tour.addStep({
            id: 'welcome',
            title: '👋 Welcome to Handwriting Comparator',
            text: 'This tool uses OCR + AI to compare teacher and student answer sheets. Let\'s take a quick tour!',
            buttons: [
                { text: 'Skip', action: tour.cancel, classes: 'shepherd-btn-skip' },
                { text: 'Start Tour →', action: tour.next }
            ]
        });

        tour.addStep({
            id: 'config',
            title: '⚙️ Configuration Panel',
            text: 'Adjust OCR confidence threshold and similarity boundary. Toggle spaCy for more accurate linguistic analysis.',
            attachTo: { element: '.sidebar-panel', on: 'right' },
            buttons: [
                { text: '← Back', action: tour.back },
                { text: 'Next →', action: tour.next }
            ]
        });

        tour.addStep({
            id: 'upload',
            title: '📤 Upload Answer Sheets',
            text: 'Drag & drop or click to upload the teacher\'s answer key and the student\'s submission (JPG/PNG).',
            attachTo: { element: '.upload-section', on: 'right' },
            buttons: [
                { text: '← Back', action: tour.back },
                { text: 'Next →', action: tour.next }
            ]
        });

        tour.addStep({
            id: 'compare',
            title: '🔍 Run Comparison',
            text: 'Click "Run Handwriting Comparison" to start the AI pipeline — OCR, semantic similarity, and math equivalence checks.',
            attachTo: { element: '#compare-btn', on: 'top' },
            buttons: [
                { text: '← Back', action: tour.back },
                { text: 'Got it! 🎉', action: tour.complete }
            ]
        });

        tour.on('complete', () => localStorage.setItem('hc-tour-done', 'true'));
        tour.on('cancel',   () => localStorage.setItem('hc-tour-done', 'true'));

        // Small delay so page renders fully first
        setTimeout(() => tour.start(), 800);
    }
});

