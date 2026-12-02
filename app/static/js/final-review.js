import {maxPhotoCount} from "./config.js";
import {
    finalReview,
    photoPreviewContainer,
    photoInput,
    photoError,
    finalWarning
} from "./dom.js";
import {renderPhotoPreviews, showPhotoError, validatePhoto} from "./photos.js";
import {toggleSectionForm} from "./section.js";
import {state} from "./state.js";
import {validateFinalReviewForm} from "./validation.js";


// =========================================
// INITIALIZATION
// =========================================

export function initFinalReview() {
    // Final review navigation
    finalReview.sectionButton.addEventListener("click", () => {
        toggleSectionForm(finalReview);
    });

    finalReview.continueButton.addEventListener("click", () => {
        if (!validateFinalReviewForm(finalReview)) {
            return;
        }

        toggleSectionForm(finalReview);
        finalWarning.classList.remove("is-hidden");
    });


    // Photo upload
    photoInput.addEventListener("change", () => {
        photoError.textContent = "";

        const newFiles = photoInput.files;

        if (state.selectedPhotos.length + newFiles.length > maxPhotoCount) {
            showPhotoError(`You can select a maximum of ${maxPhotoCount} photos.`, photoError);
            photoInput.value = "";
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
        photoInput.value = "";
    });
}
