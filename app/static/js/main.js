import {initAddressSearch} from "./address-search.js";
import {sendCafeSuggestion} from "./api.js";
import {initCafeSearch} from "./cafe-search.js";
import {
    cafeSuggestionForm,
    information,
    cafePhone,
    cafeEmail,
    cafeWebsite,
    cafeInstagram,
    features,
    openingHours,
    openingDays,
    finalReview,
    submissionMessage,
    finalWarningSubmitButton
} from "./dom.js";
import {initFinalReview} from "./final-review.js";
import {initFeatures} from "./features.js";
import {getUserLocation} from "./geolocation.js";
import {initInformation} from "./information.js";
import {initOpeningHours, updateOpeningScheduleData} from "./opening-hours.js";
import {state} from "./state.js";
import {
    createCafeSuggestionFormData,
    collectCafeSuggestionData
} from "./suggestion.js";
import {
    validateFeaturesForm,
    validateFinalReviewForm,
    validateInformationForm,
    validateOpeningHoursForm
} from "./validation.js";


// =========================================
// INITIALIZATION
// =========================================

async function initializeLocation() {
    try {
        state.userLocation = await getUserLocation();
    } catch (error) {
        console.log("Location unavailable:", error);
    }
}


// =========================================
// FORM VALIDATION
// =========================================

function validateSuggestionForm() {
    const informationValid = validateInformationForm(
        information,
        cafePhone,
        cafeEmail,
        cafeWebsite,
        cafeInstagram
    );

    const featuresValid = validateFeaturesForm(features);
    const openingHoursValid = validateOpeningHoursForm(openingDays, openingHours);
    const finalReviewValid = validateFinalReviewForm(finalReview);

    return informationValid && featuresValid && openingHoursValid && finalReviewValid;
}


// =========================================
// FORM SUBMISSION
// =========================================

async function submitCafeSuggestion() {
    const scheduleData = updateOpeningScheduleData();

    const cafeSuggestion = collectCafeSuggestionData(
        state.cafeGeoapifyId,
        state.cafeLatitude,
        state.cafeLongitude,
        cafeSuggestionForm,
        scheduleData
    );

    const completeFormData = createCafeSuggestionFormData(
        cafeSuggestion,
        state.selectedPhotos
    );

    submissionMessage.textContent = "";

    try {
        await sendCafeSuggestion(completeFormData);
        submissionMessage.textContent = "Café suggestion submitted successfully.";
    } catch (error) {
        submissionMessage.textContent = error.message;
    }
}


// =========================================
// APPLICATION START
// =========================================

initializeLocation();

initCafeSearch();
initInformation();
initAddressSearch();
initFeatures();
initOpeningHours();
initFinalReview();


// =========================================
// SUBMIT EVENT
// =========================================

finalWarningSubmitButton.addEventListener("click", () => {
    if (!validateSuggestionForm()) {
        return;
    }

    submitCafeSuggestion();
});
