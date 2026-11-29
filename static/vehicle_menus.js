function connectYearToMake(carNumber) {
    const yearMenu = document.querySelector(`[name="year${carNumber}"]`);
    const makeMenu = document.querySelector(`[name="make${carNumber}"]`);

    yearMenu.addEventListener("change", async () => {
        const year = yearMenu.value;
        const placeholder = new Option("Select make", "");
        makeMenu.replaceChildren(placeholder);
        makeMenu.disabled = true;

        if (!year) {
            return;
        }

        placeholder.text = "Loading makes...";
        try {
            const response = await fetch(`/makes/${year}`);
            if (!response.ok) {
                throw new Error("Could not load makes");
            }
            const makes = await response.json();

            // A newer year selection may have replaced this placeholder.
            if (makeMenu.options[0] !== placeholder) {
                return;
            }

            placeholder.text = makes.length ? "Select make" : "No makes available";
            for (const make of makes) {
                makeMenu.add(new Option(make, make));
            }
            makeMenu.disabled = makes.length === 0;
        } catch {
            placeholder.text = "Could not load makes";
        }
    });
}

connectYearToMake(1);
connectYearToMake(2);
