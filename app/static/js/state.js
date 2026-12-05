// =========================================
// SHARED APPLICATION STATE
// =========================================

export const state = {
    userLocation: null,
    cafeGeoapifyId: null,
    cafeLatitude: null,
    cafeLongitude: null,

    selectedAddress: {
        address: "",
        city: "",
        postCode: "",
        latitude: null,
        longitude: null
    },

    selectedPhotos: [],
};
