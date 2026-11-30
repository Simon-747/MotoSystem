document.addEventListener('DOMContentLoaded', () => {

    const searchInput = document.getElementById('part-search');
    const partCards = document.querySelectorAll('.part-card');

    if (!searchInput || partCards.length === 0) {
        console.error('No se encontró el buscador o las tarjetas de repuestos.');
        return;
    }

    function searchParts() {

        const searchText = searchInput.value.trim().toLowerCase();

        partCards.forEach(card => {

            const partName = card.querySelector('.title').textContent
                .trim()
                .toLowerCase();

            card.style.display = partName.includes(searchText) ? '' : 'none';

        });

    }

    searchInput.addEventListener('input', searchParts);

});
