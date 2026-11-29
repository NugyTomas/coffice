export const state = {
    userLocation: null,
    cafeGeoapifyId: null,
    cafeLatitude: null,
    cafeLongitude: null,
    selectedAddress: {address: "", city: "", postCode: "", latitude: null, longitude: null},
    selectedPhotos: [],
    openingSchedule: {
        monday: [],
        tuesday: [],
        wednesday: [],
        thursday: [],
        friday: [],
        saturday: [],
        sunday: []
    },
};