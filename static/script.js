// DOM 元素
const fileInput = document.getElementById("fileInput");
const uploadBtn = document.getElementById("uploadBtn");
const plateInput = document.getElementById("plateInput");
const digitsDisplay = document.getElementById("digitsDisplay");
const targetInput = document.getElementById("targetInput");
const solveBtn = document.getElementById("solveBtn");
const resultArea = document.getElementById("resultArea");
const resultContent = document.getElementById("resultContent");
const errorArea = document.getElementById("errorArea");
const errorContent = document.getElementById("errorContent");
const loadingArea = document.getElementById("loadingArea");

// 手动输入车牌号时自动提取数字
plateInput.addEventListener("input", function () {
    const plateNumber = this.value.trim();
    if (!plateNumber) {
        digitsDisplay.value = "";
        hideError();
        hideResult();
        return;
    }
    extractDigits(plateNumber);
});

// 上传车牌照片识别
function uploadPhoto() {
    const file = fileInput.files[0];
    if (!file) {
        showError("请先选择图片文件");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    showLoading();
    hideError();
    hideResult();

    fetch("/api/recognize", {
        method: "POST",
        body: formData,
    })
        .then((response) => response.json())
        .then((data) => {
            hideLoading();
            if (data.success) {
                plateInput.value = data.data.plate_number;
                digitsDisplay.value = data.data.digits;
            } else {
                showError(data.message);
            }
        })
        .catch((error) => {
            hideLoading();
            showError("网络错误，请重试");
        });
}

// 提取车牌数字
function extractDigits(plateNumber) {
    fetch("/api/extract", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ plate_number: plateNumber }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (data.success) {
                digitsDisplay.value = data.data.digits;
                hideError();
                hideResult();
            } else {
                digitsDisplay.value = "";
                showError(data.message);
            }
        })
        .catch((error) => {
            digitsDisplay.value = "";
            showError("网络错误，请重试");
        });
}

// 运算求解
function solve() {
    const digits = digitsDisplay.value.trim();
    const target = targetInput.value.trim();

    if (!digits) {
        showError("请先输入或上传车牌号");
        return;
    }

    if (!target) {
        showError("请输入目标数字");
        return;
    }

    showLoading();
    hideError();
    hideResult();

    fetch("/api/solve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ digits: digits, target: parseInt(target) }),
    })
        .then((response) => response.json())
        .then((data) => {
            hideLoading();
            if (data.success) {
                if (data.data.expression) {
                    showResult(data.data.expression, data.data.result);
                } else {
                    showError(data.message);
                }
            } else {
                showError(data.message);
            }
        })
        .catch((error) => {
            hideLoading();
            showError("网络错误，请重试");
        });
}

// 显示结果
function showResult(expression, result) {
    resultContent.innerHTML =
        '<div class="expression">' +
        expression +
        " = " +
        result +
        "</div>" +
        '<div class="result-label">运算结果</div>';
    resultArea.style.display = "block";
    errorArea.style.display = "none";
}

// 显示错误
function showError(message) {
    errorContent.textContent = message;
    errorArea.style.display = "block";
    resultArea.style.display = "none";
}

// 隐藏结果
function hideResult() {
    resultArea.style.display = "none";
}

// 隐藏错误
function hideError() {
    errorArea.style.display = "none";
}

// 显示加载
function showLoading() {
    loadingArea.style.display = "flex";
    uploadBtn.disabled = true;
    solveBtn.disabled = true;
}

// 隐藏加载
function hideLoading() {
    loadingArea.style.display = "none";
    uploadBtn.disabled = false;
    solveBtn.disabled = false;
}
