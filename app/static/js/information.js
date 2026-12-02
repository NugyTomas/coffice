import {
    information,
    cafeName,
    cafeAddress,
    cafePhone,
    cafeEmail,
    cafeWebsite,
    cafeInstagram,
    features,
} from "./dom.js";
import {formatInstagramUsername, formatPhoneNumber} from "./format.js";
import {showSectionForm, toggleSectionForm} from "./section.js";
import {validateInformationForm} from "./validation.js"


export function initInformation() {
    information.sectionButton.addEventListener("click", () => {
        toggleSectionForm(information);
    });

    information.continueButton.addEventListener("click", () => {
        if (!validateInformationForm(information, cafePhone, cafeEmail, cafeWebsite, cafeInstagram)) {
            return;
        }

        toggleSectionForm(information);
        showSectionForm(features);
    });

    [cafeName, cafeAddress].forEach(field => {
        field.addEventListener("blur", () => {
            field.value = field.value.trim().replace(/\s{2,}/g, " ");
        });
    });

    cafePhone.addEventListener("input", () => {
        cafePhone.value = formatPhoneNumber(cafePhone.value);
    });

    [cafeEmail, cafeWebsite].forEach(field => {
        field.addEventListener("input", () => {
            field.value = field.value.replace(/\s/g, "");
        });
    });

    cafeInstagram.addEventListener("input", () => {
        let username = cafeInstagram.value.toLowerCase().replace(/[^a-z0-9._]/g, "");
        username = username.replace(/\.{2,}/g, ".").slice(0, 30);
        cafeInstagram.value = username ? "@" + username : "";
    });

    cafeInstagram.addEventListener("blur", () => {
        cafeInstagram.value = formatInstagramUsername(cafeInstagram.value);
    });
}