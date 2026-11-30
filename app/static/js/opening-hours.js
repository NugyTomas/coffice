import {days} from "./config.js";
import {openingDays} from "./dom.js";
import {formatTime} from "./format.js";


export function resetOpeningHours() {
    openingDays.forEach(day => {
        const openingInterval = day.querySelectorAll(".opening-interval");
        openingInterval.forEach(interval => {
            const removeIntervalButton = interval.querySelector(".opening-interval-remove");

            if (removeIntervalButton) {
                removeIntervalButton.click();
            }
        })

        const radioButtons = day.querySelectorAll('input[type="radio"]');
        radioButtons.forEach(radio => {
            radio.checked = false;
        });

    });

    days.forEach(dayName => {
        const openingTimeInput = document.querySelector(`input[name="${dayName}-open"]`);
        const closingTimeInput = document.querySelector(`input[name="${dayName}-close"]`);

        openingTimeInput.value = "";
        closingTimeInput.value = "";
    });

}

export function fillCafeOpeningHours(cafeOpeningHours) {
    const openingSchedule = {
        monday: [],
        tuesday: [],
        wednesday: [],
        thursday: [],
        friday: [],
        saturday: [],
        sunday: []
    }

    const today = new Date();
    today.setHours(0, 0, 0, 0);

    const nextWeek = new Date(today);
    nextWeek.setDate(today.getDate() + 7);

    const queryStart = new Date(today);
    queryStart.setDate(queryStart.getDate() - 1);

    const queryEnd = new Date(today);
    queryEnd.setDate(queryEnd.getDate() + 8);

    const openingHoursParser = new opening_hours(cafeOpeningHours);
    const intervals = openingHoursParser.getOpenIntervals(queryStart, queryEnd);


    const mergedIntervals = [];

    intervals.forEach(([start, end]) => {
        const last = mergedIntervals[mergedIntervals.length - 1];
        if (last && last[1].getTime() === start.getTime()) {
            last[1] = end;
        } else {
            mergedIntervals.push([start, end]);
        }
    });

    const relevantIntervals = [];
    mergedIntervals.forEach(interval => {
        const start = interval[0];

        if (start >= today && start < nextWeek) {
            relevantIntervals.push(interval);
        }

    });

    relevantIntervals.forEach(([start, end]) => {
        const day = days[start.getDay()];

        openingSchedule[day].push({
            open: formatTime(start), close: formatTime(end)
        });
    });


    days.forEach(day => {
        openingSchedule[day].forEach((schedule, index) => {
            const openingDayElement = document.querySelector(`[data-day="${day}"]`);

            const openRadioButton = openingDayElement.querySelector(`input[name="${day}"][value="open"]`);
            openRadioButton.click();


            if (index > 0) {
                const addIntervalButton = openingDayElement.querySelector(".opening-interval-add")
                addIntervalButton.click();
            }

            const openingTimeInputs = openingDayElement.querySelectorAll(`input[name="${day}-open"]`);
            const closingTimeInputs = openingDayElement.querySelectorAll(`input[name="${day}-close"]`);

            openingTimeInputs[index].value = schedule.open;
            closingTimeInputs[index].value = schedule.close;
        });

    });
}

export function updateOpeningScheduleData() {
    const scheduleData = {};

    days.forEach(day => {
        const openingDayElement = document.querySelector(`[data-day="${day}"]`);

        const selectedStatus = openingDayElement.querySelector(`input[name="${day}"]:checked`);

        const intervals = [];

        if (selectedStatus?.value === "open") {
            const openingTimeInputs = openingDayElement.querySelectorAll(`input[name="${day}-open"]`);

            const closingTimeInputs = openingDayElement.querySelectorAll(`input[name="${day}-close"]`);

            for (let i = 0; i < openingTimeInputs.length; i++) {
                intervals.push({
                    open: openingTimeInputs[i].value, close: closingTimeInputs[i].value
                });
            }
        }

        scheduleData[day] = {
            status: selectedStatus?.value, intervals: intervals
        };
    });

    return scheduleData
}

function setDayStatus(dayElement, status) {
    const radioButton = dayElement.querySelector(`input[type="radio"][value="${status}"]`);
    if (radioButton) {
        radioButton.checked = true;
    }

    const allOpeningIntervals = dayElement.querySelectorAll(".opening-interval");
    allOpeningIntervals.forEach(interval => {
        if (status === "open") {
            interval.classList.remove("is-hidden");
        } else {
            interval.classList.add("is-hidden");
        }
    });
}

function addInterval(dayElement) {
    const openingIntervalTemplate = dayElement.querySelector(".opening-interval");
    if (!openingIntervalTemplate) {
        throw new Error("Opening interval template not found.");
    }

    const newInterval = openingIntervalTemplate.cloneNode(true);

    const removeIntervalButton = newInterval.querySelector(".opening-interval-add");
    removeIntervalButton.textContent = "-";
    removeIntervalButton.classList.remove("opening-interval-add");
    removeIntervalButton.classList.add("opening-interval-remove");

    removeIntervalButton.addEventListener("click", () => {
        removeInterval(dayElement, newInterval);
    });

    const newOpeningTime = newInterval.querySelector("input[name$='-open']");
    const newClosingTime = newInterval.querySelector("input[name$='-close']");
    newOpeningTime.value = "";
    newClosingTime.value = "";

    const addIntervalButton = dayElement.querySelector(".opening-interval-add");
    addIntervalButton.classList.add("is-hidden");

    const openingIntervalsContainer = dayElement.querySelector(".opening-intervals");
    openingIntervalsContainer.append(newInterval);
}

function removeInterval(dayElement, intervalElement) {
    const addIntervalButton = dayElement.querySelector(".opening-interval-add");
    intervalElement.remove();
    addIntervalButton.classList.remove("is-hidden");
}

export function initOpeningHours() {
    openingDays.forEach(dayElement => {
        const statusRadios = dayElement.querySelectorAll('input[type="radio"]');

        statusRadios.forEach(radio => {
            radio.addEventListener("change", () => {
                setDayStatus(dayElement, radio.value)
            });
        });

        const openRadio = dayElement.querySelector('input[type="radio"][value="open"]');
        dayElement.addEventListener("input", (event) => {
            if (event.target.matches('input[type="time"]') && !openRadio.checked) {
                setDayStatus(dayElement, "open")
            }
        });

        const addIntervalButton = dayElement.querySelector(".opening-interval-add");
        addIntervalButton.addEventListener("click", () => {
            addInterval(dayElement)
        });
    });
}