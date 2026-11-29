import {initAddressSearch} from "./address-search.js";
import {sendCafeSuggestion} from "./api.js";
import {initCafeSearch} from "./cafe-search.js";
import {maxPhotoCount} from "./config.js";
import {
    cafeSuggestionForm,
    information,
    cafeName,
    cafeAddress,
    cafePostCode,
    cafePhone,
    cafeEmail,
    cafeWebsite,
    cafeInstagram,
    features,
    openingHours,
    openingDays,
    finalReview,
    photoPreviewContainer,
    photoInput,
    photoError,
    finalWarning,
    finalWarningSubmitButton,
    submissionMessage
} from "./dom.js";
import {formatInstagramUsername, formatPhoneNumber, formatPostalCode} from "./format.js";
import {getUserLocation} from "./geolocation.js";
import {updateOpeningScheduleData} from "./opening-hours.js";
import {renderPhotoPreviews, showPhotoError, validatePhoto} from "./photos.js";
import {showSectionForm, toggleSectionForm} from "./section.js";
import {state} from "./state.js";
import {createCafeSuggestionFormData, collectCafeSuggestionData} from "./suggestion.js";
import {
    validateFeaturesForm,
    validateFinalReviewForm,
    validateInformationForm,
    validateOpeningHoursForm
} from "./validation.js";

// =========================================
// FUNCTIONS
// =========================================

//================ LOCATION ================
async function initializeLocation() {
    try {
        state.userLocation = await getUserLocation();
    } catch (error) {
        console.log("Location unavailable:", error);
    }
}

//================ SUBMIT ================
function validateSuggestionForm() {
    const informationValid = validateInformationForm(information, cafePhone, cafeEmail, cafeWebsite, cafeInstagram);
    const featuresValid = validateFeaturesForm(features);
    const openingHoursValid = validateOpeningHoursForm(openingDays, openingHours);
    const finalReviewValid = validateFinalReviewForm(finalReview);

    return informationValid && featuresValid && openingHoursValid && finalReviewValid;
}

async function prepareCafeSuggestion() {
    const scheduleData = updateOpeningScheduleData();
    const cafeSuggestion = collectCafeSuggestionData(state.cafeGeoapifyId, state.cafeLatitude, state.cafeLongitude, cafeSuggestionForm, scheduleData);

    const completeFormData = createCafeSuggestionFormData(cafeSuggestion, state.selectedPhotos);

    submissionMessage.textContent = "";

    try {
        await sendCafeSuggestion(completeFormData);
        submissionMessage.textContent = "Café suggestion submitted successfully.";
    } catch (error) {
        submissionMessage.textContent = error.message;
    }
}

initializeLocation();

// =========================================
// EVENT-LISTENERS
// =========================================
initCafeSearch();
initAddressSearch();

//================ BASIC-INFORMATION ================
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

cafePostCode.addEventListener("input", () => {
    cafePostCode.value = formatPostalCode(cafePostCode.value);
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

//================ FEATURES ================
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

//================ OPENING-HOURS ================
openingHours.sectionButton.addEventListener("click", () => {
    toggleSectionForm(openingHours);
});

openingHours.continueButton.addEventListener("click", () => {
    if (!validateOpeningHoursForm(openingDays, openingHours)) {
        return;
    }

    toggleSectionForm(openingHours);
    showSectionForm(finalReview);

})

openingDays.forEach(dayElement => {
    const statusRadios = dayElement.querySelectorAll('input[type="radio"]');
    const openRadio = dayElement.querySelector('input[type="radio"][value="open"]');
    const openingIntervalTemplate = dayElement.querySelector(".opening-interval");
    const openingIntervalsContainer = dayElement.querySelector(".opening-intervals");
    const addIntervalButton = dayElement.querySelector(".opening-interval-add");

    statusRadios.forEach(radio => {
        radio.addEventListener("change", () => {
            const allOpeningIntervals = dayElement.querySelectorAll(".opening-interval");

            if (radio.value === "open") {
                allOpeningIntervals.forEach(interval => {
                    interval.classList.remove("is-hidden");
                });

            } else {
                allOpeningIntervals.forEach(interval => {
                    interval.classList.add("is-hidden");
                });
            }
        });
    });

    dayElement.addEventListener("input", (event) => {
        if (!event.target.matches('input[type="time"]')) {
            return;
        }

        if (!openRadio.checked) {
            openRadio.click();
        }
    });

    addIntervalButton.addEventListener("click", () => {
        const newInterval = openingIntervalTemplate.cloneNode(true);
        const newOpeningTime = newInterval.querySelector("input[name$='-open']");
        const newClosingTime = newInterval.querySelector("input[name$='-close']");
        const removeIntervalButton = newInterval.querySelector(".opening-interval-add");

        removeIntervalButton.textContent = "-";
        removeIntervalButton.classList.remove("opening-interval-add");
        removeIntervalButton.classList.add("opening-interval-remove");

        newOpeningTime.value = "";
        newClosingTime.value = "";

        addIntervalButton.classList.add("is-hidden");

        removeIntervalButton.addEventListener("click", () => {
            newInterval.remove();
            addIntervalButton.classList.remove("is-hidden");
        });

        openingIntervalsContainer.append(newInterval);
    });
});

//================ FINAL-REVIEW ================
finalReview.sectionButton.addEventListener("click", () => {
    toggleSectionForm(finalReview);
})

finalReview.continueButton.addEventListener("click", () => {
    if (!validateFinalReviewForm(finalReview)) {
        return
    }
    toggleSectionForm(finalReview);
    finalWarning.classList.remove("is-hidden");
});

photoInput.addEventListener("change", () => {
    photoError.textContent = "";

    const newFiles = photoInput.files;

    if (state.selectedPhotos.length + newFiles.length > maxPhotoCount) {
        showPhotoError(`You can select a maximum of ${maxPhotoCount} photos.`, photoError);
        return;
    }

    for (const file of newFiles) {
        const error = validatePhoto(file);

        if (error) {
            showPhotoError(`${file.name}: ${error}`, photoError);
            continue;
        }

        state.selectedPhotos.push(file);
    }

    renderPhotoPreviews(state.selectedPhotos, photoPreviewContainer);
});

//================ SUBMIT ================
finalWarningSubmitButton.addEventListener("click", () => {
    if (!validateSuggestionForm()) {
        return;
    }

    prepareCafeSuggestion();
})




