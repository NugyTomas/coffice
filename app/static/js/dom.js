import {getSection} from "./section.js";


// =========================================
// CAFE SUGGESTION
// =========================================

export const cafeSuggestionForm = document.querySelector(".cafe-suggestion-form");

export const searchInput = document.getElementById("cafe-search-input");
export const suggestions = document.querySelector(".cafe-suggestions");
export const manualCafeButton = document.querySelector(".manual-cafe-button");


// =========================================
// BASIC INFORMATION
// =========================================

export const information = getSection(".basic-information");

export const cafeName = document.getElementById("cafe-name");
export const cafeCity = document.getElementById("cafe-city");
export const cafeAddress = document.getElementById("cafe-address");
export const cafeAddressSuggestions = document.querySelector(".cafe-address-suggestions");
export const cafePostCode = document.getElementById("cafe-postal-code");
export const cafePhone = document.getElementById("cafe-phone");
export const cafeEmail = document.getElementById("cafe-email");
export const cafeWebsite = document.getElementById("cafe-website");
export const cafeInstagram = document.getElementById("cafe-instagram");


// =========================================
// FEATURES
// =========================================

export const features = getSection(".features");

export const cardPayment = document.getElementById("card-yes");


// =========================================
// OPENING HOURS
// =========================================

export const openingHours = getSection(".opening-hours");

export const openingDays = document.querySelectorAll(".opening-day");


// =========================================
// FINAL REVIEW
// =========================================

export const finalReview = getSection(".final-review");

export const photoPreviewContainer = document.querySelector(".photo-preview-container");
export const photoInput = document.getElementById("cafe-photo-input");
export const photoError = document.getElementById("photo-error");


// =========================================
// SUBMISSION
// =========================================

export const finalWarning = document.querySelector(".final-warning");
export const finalWarningSubmitButton = document.querySelector(".submit-btn");
export const submissionMessage = document.querySelector(".submission-message");
