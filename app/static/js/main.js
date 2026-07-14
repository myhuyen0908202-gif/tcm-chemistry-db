// TCM Decoction Chemistry Database - Main JS

document.addEventListener('DOMContentLoaded', function () {
    // Auto-render KaTeX elements with class "katex-render"
    var katexElements = document.querySelectorAll('.katex-render');
    katexElements.forEach(function (el) {
        try {
            katex.render(el.textContent, el, { throwOnError: false });
        } catch (e) {
            el.textContent = el.textContent;
        }
    });

    // Table search filter (for admin list pages)
    var searchInput = document.getElementById('table-filter');
    if (searchInput) {
        searchInput.addEventListener('keyup', function () {
            var term = this.value.toLowerCase();
            var rows = document.querySelectorAll('tbody tr');
            rows.forEach(function (row) {
                row.style.display = row.textContent.toLowerCase().includes(term) ? '' : 'none';
            });
        });
    }

    // Confirm delete buttons
    var deleteButtons = document.querySelectorAll('[data-confirm]');
    deleteButtons.forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            if (!confirm(btn.dataset.confirm || '确认删除?')) {
                e.preventDefault();
            }
        });
    });
});
