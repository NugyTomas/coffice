import {saveAddressDetails} from "./address-search.js";
import {apiRequest} from "./api.js";
import {
    cafeAddress,
    cafeCity,
    cafeEmail,
    cafeName,
    cafePhone,
    cafePostCode,
    cafeWebsite,
    cardPayment,
    information,
    manualCafeButton,
    searchInput,
    suggestions
} from "./dom.js";
import {buildStreetAddress, formatPhoneNumber, formatPostalCode} from "./format.js";
import {fillCafeOpeningHours, resetOpeningHours} from "./opening-hours.js";
import {showInformationForm} from "./section.js";
import {state} from "./state.js";


// =========================================
// STATE
// =========================================

let searchRequestId = 0;
let autocompleteController = null;
let placeDetailsController = null;
let originalCafeName = "";


// =========================================
// CAFE SEARCH
// =========================================

function getCafeData(text) {
    if (autocompleteController) {
        autocompleteController.abort();
    }

    autocompleteController = new AbortController();

    let url = `/api/geoapify/autocomplete?text=${encodeURIComponent(text)}&type=amenity&filter=countrycode:cz&limit=20&format=json`;

    if (state.userLocation) {
        url += `&bias=proximity:${state.userLocation.lon},${state.userLocation.lat}`;
    }

    return apiRequest(url, autocompleteController.signal);
}


function getPlaceDetails(placeId, signal) {
    const url = `/api/geoapify/place-details?id=${encodeURIComponent(placeId)}`;

    return apiRequest(url, signal);
}


async function loadCafeDetails(placeId) {
    if (placeDetailsController) {
        placeDetailsController.abort();
    }

    placeDetailsController = new AbortController();

    return getPlaceDetails(placeId, placeDetailsController.signal);
}


async function selectCafe(result) {
    searchRequestId++;
    suggestions.style.display = "none";
    searchInput.value = `${result.name}, ${result.address_line2}`;
    state.cafeGeoapifyId = null;

    try {
        const placeDetails = await loadCafeDetails(result.place_id);

        if (!placeDetails.features || placeDetails.features.length === 0) {
            console.error("No place details found.");
            return;
        }

        state.cafeGeoapifyId = result.place_id;

        const cafeDetails = placeDetails.features[0].properties;

        fillCafeDetails(cafeDetails);
        saveAddressDetails(cafeDetails);

        const cafeOpeningHours = cafeDetails.opening_hours;

        try {
            resetOpeningHours();

            if (cafeOpeningHours) {
                fillCafeOpeningHours(cafeOpeningHours);
            }
        } catch (error) {
            console.error("Failed to process opening hours:", error);
        }

    } catch (error) {
        if (error.name !== "AbortError") {
            console.error("Failed to get place details:", error);
        }
    }

    showInformationForm(information);
}


function fillCafeDetails(cafeDetails) {
    cafeName.value = cafeDetails.name || "";
    cafeCity.value = cafeDetails.city || "";
    cafeAddress.value = buildStreetAddress(cafeDetails);
    cafePostCode.value = formatPostalCode(cafeDetails.postcode) || "";
    cafePhone.value = formatPhoneNumber(cafeDetails.contact?.phone) || "";
    cafeEmail.value = cafeDetails.contact?.email || "";
    cafeWebsite.value = cafeDetails.website || "";

    state.cafeLatitude = cafeDetails.lat;
    state.cafeLongitude = cafeDetails.lon;

    cardPayment.checked = !!(
        cafeDetails.payment_options?.debit_cards ||
        cafeDetails.payment_options?.credit_cards
    );

    originalCafeName = cafeName.value;
}


// =========================================
// INITIALIZATION
// =========================================

export function initCafeSearch() {
    // Hide suggestions when clicking outside the search area
    document.addEventListener("click", (event) => {
        const clickedInsideCafeSearch =
            searchInput.contains(event.target) ||
            suggestions.contains(event.target);

        if (!clickedInsideCafeSearch) {
            searchRequestId++;

            if (autocompleteController) {
                autocompleteController.abort();
            }

            suggestions.style.display = "none";
        }
    });


    // Cafe autocomplete
    searchInput.addEventListener("input", async () => {
        const text = searchInput.value.trim();

        if (text.length < 3) {
            suggestions.style.display = "none";
            suggestions.textContent = "";
            searchRequestId++;
            return;
        }

        const requestId = ++searchRequestId;

        try {
            const data = await getCafeData(text);

            if (requestId !== searchRequestId) {
                return;
            }

            suggestions.textContent = "";

            let cafeFound = false;

            data.results.forEach(result => {
                if (result.category !== "catering.cafe") {
                    return;
                }

                cafeFound = true;

                const item = document.createElement("div");
                item.classList.add("suggestion-item");

                const name = document.createElement("strong");
                name.textContent = result.name;

                const address = document.createElement("small");
                address.textContent = result.address_line2;

                item.append(name, document.createTextNode(", "), address);

                if (result.coffice_status) {
                    item.classList.add("suggestion-item-disabled");

                    const badge = document.createElement("span");
                    badge.classList.add("suggestion-badge");
                    badge.textContent = result.coffice_status === "approved"
                        ? "Already on Coffice"
                        : "Waiting for approval";

                    item.appendChild(badge);
                } else {
                    item.addEventListener("click", () => selectCafe(result));
                }

                suggestions.appendChild(item);
            });

            suggestions.style.display = cafeFound ? "block" : "none";

        } catch (error) {
            if (error.name !== "AbortError") {
                console.error("Autocomplete request failed:", error);
            }
        }
    });


    // Show suggestions when focusing the search field
    searchInput.addEventListener("focus", () => {
        if (searchInput.value.trim().length >= 3 && suggestions.children.length > 0) {
            suggestions.style.display = "block";
        }
    });


    // Switch to manual cafe entry
    manualCafeButton.addEventListener("click", () => {
        showInformationForm(information);
    });


    // Invalidate Geoapify ID when the cafe name is changed
    cafeName.addEventListener("blur", () => {
        if (cafeName.value.trim() !== originalCafeName.trim()) {
            state.cafeGeoapifyId = null;
        }
    });
}
