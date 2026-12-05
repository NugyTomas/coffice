import {
    information,
    cafeName,
    cafeAddress,
    cafePhone,
    cafeEmail,
    cafeWebsite,
    cafeInstagram,
    features
} from "./dom.js";
import {formatInstagramUsername, formatPhoneNumber} from "./format.js";
import {showSectionForm, toggleSectionForm} from "./section.js";
import {validateInformationForm} from "./validation.js";


// =========================================
// INITIALIZATION
// =========================================

export function initInformation() {
    // Toggle the information section
    information.sectionButton.addEventListener("click", () => {
        toggleSectionForm(information);
    });


    // Validate information and continue to features
    information.continueButton.addEventListener("click", () => {
        if (!validateInformationForm(information, cafePhone, cafeEmail, cafeWebsite, cafeInstagram)) {
            return;
        }

        toggleSectionForm(information);
        showSectionForm(features);
    });


    // Normalize name and address fields
    [cafeName, cafeAddress].forEach(field => {
        field.addEventListener("blur", () => {
            field.value = field.value.trim().replace(/\s{2,}/g, " ");
        });
    });


    // Format phone number while typing
    cafePhone.addEventListener("input", () => {
        cafePhone.value = formatPhoneNumber(cafePhone.value);
    });


    // Remove whitespace from email and website
    [cafeEmail, cafeWebsite].forEach(field => {
        field.addEventListener("input", () => {
            field.value = field.value.replace(/\s/g, "");
        });
    });


    // Normalize Instagram username while typing
    cafeInstagram.addEventListener("input", () => {
        let username = cafeInstagram.value.toLowerCase().replace(/[^a-z0-9._]/g, "");
        username = username.replace(/\.{2,}/g, ".").slice(0, 30);

        cafeInstagram.value = username ? "@" + username : "";
    });


    // Apply final Instagram formatting when leaving the field
    cafeInstagram.addEventListener("blur", () => {
        cafeInstagram.value = formatInstagramUsername(cafeInstagram.value);
    });
}
