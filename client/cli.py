function checkForNotifications() {
    const userId = sessionStorage.getItem('user_id');
    const notificationArea = document.getElementById('notification-area');
    const notificationText = document.getElementById('notification-text');
    const lastCheckedTime = sessionStorage.getItem(NOTIF_STORAGE_KEY) || ''; // 获取上次检查时间

    if (!userId || !notificationArea) return;

    // 1. 发送 POST 请求，将上次检查时间发送给后端
    fetch(SERVER_URL + `/api/user/notifications/${userId}`, {
        method: 'POST', // 使用 POST
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ last_checked_time: lastCheckedTime }) // 发送上次检查时间
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success' && data.notifications.length > 0) {
            
            // 2. 显示通知（只显示最新的一条）
            const latestNotif = data.notifications[0];
            let message = '';
            
            if (latestNotif.Status === 'Approved') {
                message = `Your reservation (${latestNotif.Location} on ${latestNotif.Scheduled_Date} ${latestNotif.Scheduled_Time}) has been approved!`;
                // 设置绿色高亮
                notificationArea.style.cssText = 'display: block; background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; padding: 10px; margin-bottom: 20px; border-radius: 5px;';
            } else if (latestNotif.Status === 'Denied') {
                message = `Sorry, Your reservation on ${latestNotif.Scheduled_Date} at (${latestNotif.Location}) has been denied.`;
                // 设置红色高亮
                notificationArea.style.cssText = 'display: block; background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; padding: 10px; margin-bottom: 20px; border-radius: 5px;';
            }

            notificationText.textContent = message;
            
            // 3. 更新上次检查时间
            // 使用服务器返回的当前时间作为下一次检查的起点，确保精确
            if (data.current_server_time) {
                sessionStorage.setItem(NOTIF_STORAGE_KEY, data.current_server_time);
            }

            // 4. 刷新预约列表
            loadReservations();

            // 为了不让通知一直显示，设置一个定时器，例如 10 秒后隐藏
            setTimeout(() => {
                notificationArea.style.display = 'none';
            }, 10000); // 10 秒后隐藏
            
        } else {
            // 没有新通知
            notificationArea.style.display = 'none';
        }
    })
    .catch(error => {
        console.error("Error checking notifications:", error);
    });
}


/** 启动通知轮询（每 5 秒检查一次） */
function startNotificationPolling() {
    // 启动轮询
    setInterval(checkForNotifications, 5000); // 每 5 秒检查一次
    
    // 立即运行一次，以便在页面加载时检查通知
    checkForNotifications(); 
}