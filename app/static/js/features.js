import {features, openingHours} from "./dom.js";
import {showSectionForm, toggleSectionForm} from "./section.js";
import {validateFeaturesForm} from "./validation.js";


// =========================================
// INITIALIZATION
// =========================================

export function initFeatures() {
    // Toggle the features section
    features.sectionButton.addEventListener("click", () => {
        toggleSectionForm(features);
    });


    // Validate features and continue to opening hours
    features.continueButton.addEventListener("click", () => {
        if (!validateFeaturesForm(features)) {
            return;
        }

        toggleSectionForm(features);
        showSectionForm(openingHours);
    });
}
