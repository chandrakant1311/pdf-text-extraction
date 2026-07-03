document.addEventListener("DOMContentLoaded", async () => {
    const container = document.getElementById("companies-container");
    
    try {
        const response = await fetch("/api/companies");
        if (!response.ok) throw new Error("Failed to fetch");
        
        const data = await response.json();
        const companies = data.companies;
        
        container.innerHTML = ""; // Clear loader
        
        if (companies.length === 0) {
            container.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: var(--text-secondary)">No company data found in the database.</div>`;
            return;
        }

        companies.forEach(company => {
            const card = document.createElement("div");
            card.className = "card";
            
            // Build buttons
            const webBtn = company.official_website && company.official_website !== "NOT FOUND" 
                ? `<a href="${company.official_website.startsWith('http') ? company.official_website : 'https://' + company.official_website}" target="_blank" class="link-btn primary">Website</a>`
                : `<span class="link-btn secondary disabled">No Website</span>`;
                
            const nseBtn = company.nse_link && company.nse_link !== "NOT FOUND" && company.nse_link !== null
                ? `<a href="${company.nse_link}" target="_blank" class="link-btn secondary">NSE</a>`
                : `<span class="link-btn secondary disabled">No NSE</span>`;
                
            const bseBtn = company.bse_link && company.bse_link !== "NOT FOUND" && company.bse_link !== null
                ? `<a href="${company.bse_link}" target="_blank" class="link-btn secondary">BSE</a>`
                : `<span class="link-btn secondary disabled">No BSE</span>`;

            card.innerHTML = `
                <div class="card-header">
                    <div class="pdf-tag">${company.pdf_filename}</div>
                    <h2 class="company-name">${company.company_name}</h2>
                </div>
                <div class="about-section">
                    <div class="about-title">About Us</div>
                    <div class="about-text" title="${company.about_us}">${company.about_us}</div>
                </div>
                <div class="links-container">
                    ${webBtn}
                    ${nseBtn}
                    ${bseBtn}
                </div>
            `;
            
            // Add subtle entrance animation delay
            card.style.animation = "fadeInUp 0.6s ease forwards";
            card.style.opacity = "0";
            card.style.transform = "translateY(20px)";
            
            container.appendChild(card);
        });

        // Add keyframes for stagger entrance
        const style = document.createElement('style');
        style.innerHTML = `
            @keyframes fadeInUp {
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }
        `;
        document.head.appendChild(style);

        // Stagger animation
        document.querySelectorAll('.card').forEach((el, index) => {
            el.style.animationDelay = `${index * 0.1}s`;
        });

    } catch (err) {
        console.error(err);
        container.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: #ef4444">Error loading data.</div>`;
    }
});
