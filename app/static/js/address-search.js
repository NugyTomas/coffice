import {apiRequest} from "./api.js";
import {
    cafeAddress,
    cafeAddressSuggestions,
    cafeCity,
    cafePostCode,
} from "./dom.js";
import {formatPostalCode} from "./format.js";
import {state} from "./state.js";


let addressSearchRequestId = 0;
let addressAutocompleteController = null;


// =========================================
// FUNCTIONS
// =========================================
function getCafeAddress(text) {
    if (addressAutocompleteController) {
        addressAutocompleteController.abort();
    }

    addressAutocompleteController = new AbortController();

    let url = `/api/geoapify/autocomplete?text=${encodeURIComponent(text)}&filter=countrycode:cz&limit=5&format=json`;

    if (state.userLocation) {
        url += `&bias=proximity:${state.userLocation.lon},${state.userLocation.lat}`;
    }

    return apiRequest(url, addressAutocompleteController.signal);
}

function fillAddressDetails(addressDetails) {
    cafeAddressSuggestions.style.display = "none";
    cafeAddress.value = buildStreetAddress(addressDetails);
    cafeCity.value = addressDetails.city || "";
    cafePostCode.value = formatPostalCode(addressDetails.postcode) || "";

    state.cafeLatitude = addressDetails.lat;
    state.cafeLongitude = addressDetails.lon;
}

export function buildStreetAddress(addressDetails) {
    if (addressDetails.street) {
        return addressDetails.housenumber ? `${addressDetails.street} ${addressDetails.housenumber}` : addressDetails.street;
    }

    if (addressDetails.housenumber) {
        return `${addressDetails.city || addressDetails.suburb || ""} ${addressDetails.housenumber}`.trim();
    }

    return addressDetails.address_line2?.split(",")[0].trim() || "";
}

export function saveAddressDetails(addressDetails) {
    state.selectedAddress.address = buildStreetAddress(addressDetails);
    state.selectedAddress.city = addressDetails.city || "";
    state.selectedAddress.postCode = formatPostalCode(addressDetails.postcode) || "";
    state.selectedAddress.latitude = addressDetails.lat;
    state.selectedAddress.longitude = addressDetails.lon;
}


// =========================================
// EVENT-LISTENER
// =========================================
export function initAddressSearch() {
    document.addEventListener("click", (event) => {
        const clickedInsideAddressSearch = cafeAddress.contains(event.target) || cafeAddressSuggestions.contains(event.target);

        if (!clickedInsideAddressSearch) {
            addressSearchRequestId++;

            if (addressAutocompleteController) {
                addressAutocompleteController.abort();
            }

            cafeAddressSuggestions.style.display = "none";
        }


    });

    cafeAddress.addEventListener("input", async () => {
        const text = cafeAddress.value.trim();

        if (text.length < 3) {
            cafeAddressSuggestions.style.display = "none";
            cafeAddressSuggestions.textContent = "";
            addressSearchRequestId++
            return;
        }

        const requestId = ++addressSearchRequestId;

        try {
            const data = await getCafeAddress(text);

            if (requestId !== addressSearchRequestId) {
                return;
            }
            cafeAddressSuggestions.textContent = "";

            let cafeAddressFound = false;

            data.results.forEach(result => {
                if (!result.postcode) {
                    return
                }

                cafeAddressFound = true;
                const item = document.createElement("div");
                item.classList.add("suggestion-item");

                const address = document.createElement("strong");
                address.textContent = result.formatted;

                item.appendChild(address);
                item.addEventListener("click", () => {
                    addressSearchRequestId++;
                    fillAddressDetails(result);
                    saveAddressDetails(result);
                    state.cafeGeoapifyId = null;
                });
                cafeAddressSuggestions.appendChild(item);
            });

            cafeAddressSuggestions.style.display = cafeAddressFound ? "block" : "none";

        } catch (error) {
            if (error.name !== "AbortError") {
                console.error("Autocomplete request failed:", error);
            }
        }
    });

    cafeAddress.addEventListener("focus", () => {
        if (cafeAddress.value.trim().length >= 3 && cafeAddressSuggestions.children.length > 0) {
            cafeAddressSuggestions.style.display = "block";
        }
    });

    cafeAddress.addEventListener("focusout", () => {
        cafeAddress.value = state.selectedAddress.address;
        cafeCity.value = state.selectedAddress.city;
        cafePostCode.value = state.selectedAddress.postCode;
    });
}