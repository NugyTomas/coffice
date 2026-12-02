import {features, openingHours} from "./dom.js";
import {showSectionForm, toggleSectionForm} from "./section.js";
import {validateFeaturesForm,} from "./validation.js";

export function initFeatures() {
    features.sectionButton.addEventListener("click", () => {
        toggleSectionForm(features);
    });

    features.continueButton.addEventListener("click", () => {
        if (!validateFeaturesForm(features)) {
            return;
        }

        toggleSectionForm(features);
        showSectionForm(openingHours);
    });
}