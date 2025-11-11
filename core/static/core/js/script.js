// Simple JS for interactions
document.addEventListener("DOMContentLoaded", function () {
    // Example data (you can make this dynamic later)
    const lastPeriod = new Date("2025-11-01");  // Replace with user input
    const cycleLength = 28; // average cycle
    const today = new Date();

    const nextPeriod = new Date(lastPeriod);
    nextPeriod.setDate(lastPeriod.getDate() + cycleLength);

    const ovulationDay = new Date(nextPeriod);
    ovulationDay.setDate(nextPeriod.getDate() - 14);

    const daysToPeriod = Math.ceil((nextPeriod - today) / (1000 * 60 * 60 * 24));
    const daysToOvulation = Math.ceil((ovulationDay - today) / (1000 * 60 * 60 * 24));

    let message = "";
    let bgColor = "";

    if (daysToPeriod <= 0) {
        message = "🩸 Your period is ongoing or about to start!";
        bgColor = "#ffebee";
    } 
    else if (daysToPeriod <= 7) {
        message = `⚠️ Your period is expected in ${daysToPeriod} days!`;
        bgColor = "#ffe0e0";
    } 
    else if (daysToOvulation === 0) {
        message = "🌸 Your ovulation cycle starts today!";
        bgColor = "#e0f7fa";
    } 
    else if (daysToOvulation > 0 && daysToOvulation <= 5) {
        message = `🌱 Your ovulation cycle will start in ${daysToOvulation} days.`;
        bgColor = "#e8f5e9";
    } 
    else {
        message = "💖 You're in your normal cycle days.";
        bgColor = "#f3f4f6";
    }

    const notificationContainer = document.getElementById("notificationContainer");
    notificationContainer.innerHTML = `
        <div style="
            background:${bgColor};
            padding:20px;
            margin:15px;
            border-radius:15px;
            text-align:center;
            font-weight:bold;
            font-size:18px;
            box-shadow:0 4px 10px rgba(0,0,0,0.1);
        ">
            ${message}
        </div>
    `;
});
