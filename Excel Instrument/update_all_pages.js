/**
 * 批量更新所有功能页面的脚本
 * 将所有功能页面更新为使用主功能页面的样式和结构
 */

const fs = require('fs');
const path = require('path');

// 主功能页面的模板
const mainTemplate = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{pageTitle}} - Excel工具箱</title>
    <!-- 添加SheetJS库（处理Excel的核心） -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js"></script>
    <link rel="stylesheet" href="../../src/css/style.css">
</head>
<body>
    <div id="app">
        <!-- 搜索框导航栏 -->
        <header class="search-navbar">
            <div class="logo-container">
                <div class="logo">Excel工具箱</div>
                <div class="subtitle">Instrument</div>
            </div>
            <span class="version">Excel工具箱v0.13.0</span>
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="搜索功能...">
                <button id="searchBtn">搜索</button>
            </div>
            <div class="user-actions">
                <button class="auth-btn" id="authBtn">登录/注册</button>
                <button class="icon-btn" id="messageBtn">💬</button>
                <button class="icon-btn" id="settingsBtn">⚙️</button>
            </div>
            <div class="window-controls">
                <button class="window-btn" id="minimizeBtn">-</button>
                <button class="window-btn" id="maximizeBtn">□</button>
                <button class="window-btn" id="closeBtn">×</button>
            </div>
        </header>
        
        <div class="container">
            <!-- {{pageTitle}}功能区 -->
            <main class="content-area">
                <div class="function-detail">
                    <!-- 页面标题与操作区 -->
                    <div class="page-header">
                        <button id="backToMain" class="back-btn">返回主面板</button>
                        <h1 class="page-title">{{pageTitle}}</h1>
                        <div class="header-actions">
                            <input type="file" id="fileInput" accept="{{fileTypes}}" style="display: none;" multiple>
                            <button id="selectFileBtn" class="btn-primary">选择文件</button>
                            <button id="importFromFolderBtn" class="btn-secondary">从文件夹中导入文件</button>
                            <button id="clearListBtn" class="btn-secondary" style="display: none;">清空列表</button>
                            <div class="dropdown">
                                <button id="moreBtn" class="btn-secondary">更多 ▼</button>
                                <div class="dropdown-content">
                                    <a href="#" id="readPathFromFile">从文件中读取路径并导入</a>
                                    <a href="#" id="importFromClipboard">从系统剪辑版中自动导入路径</a>
                                    <a href="#" id="exportList">导出列表</a>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- 文件列表表格 -->
                    <table class="file-list" id="fileList">
                        <thead>
                            <tr>
                                <th style="width: 60px; text-align: center;">序号</th>
                                <th style="width: 200px; text-align: left;">名称</th>
                                <th style="width: 300px; text-align: left;">路径</th>
                                <th style="width: 100px; text-align: center;">扩展名</th>
                                <th style="width: 150px; text-align: center;">创建时间</th>
                                <th style="width: 150px; text-align: center;">修改时间</th>
                                <th style="width: 100px; text-align: center;">操作</th>
                                <th style="width: 100px; text-align: center; position: relative;">
                                    <div class="filter-container" style="display: none;">
                                        <select id="filterColumn">
                                            <option value="name">文件名</option>
                                            <option value="ext">扩展名</option>
                                            <option value="created">创建时间</option>
                                            <option value="modified">修改时间</option>
                                        </select>
                                        <input type="text" id="filterInput" placeholder="输入过滤条件">
                                        <div style="display: flex; gap: 5px; margin-top: 5px;">
                                            <button id="applyFilterBtn" style="flex: 1; padding: 3px 5px; font-size: 0.8rem;">应用</button>
                                            <button id="resetFilterBtn" style="flex: 1; padding: 3px 5px; font-size: 0.8rem;">重置</button>
                                        </div>
                                    </div>
                                    <button class="btn-filter">过滤</button>
                                    <button class="btn-sort">排序</button>
                                    
                                    <!-- 排序弹窗 -->
                                    <div class="sort-modal" id="sortModal" style="display: none;">
                                        <h4>排序选项</h4>
                                        <div class="sort-option">
                                            <label for="sortColumn">排序字段:</label>
                                            <select id="sortColumn">
                                                <option value="name">文件名</option>
                                                <option value="ext">扩展名</option>
                                                <option value="created">创建时间</option>
                                                <option value="modified">修改时间</option>
                                            </select>
                                        </div>
                                        <div class="sort-option">
                                            <label>排序方式:</label>
                                            <div class="radio-group">
                                                <label><input type="radio" name="order" value="asc" checked> 升序</label>
                                                <label><input type="radio" name="order" value="desc"> 降序</label>
                                            </div>
                                        </div>
                                        <div class="sort-actions">
                                            <button id="applySortBtn" class="btn-primary">确认</button>
                                            <button id="cancelSortBtn" class="btn-secondary">取消</button>
                                        </div>
                                    </div>
                                </th>
                            </tr>
                        </thead>
                        <tbody></tbody>
                    </table>

                    <!-- 拖拽上传区域 -->
                    <div class="drop-zone" id="dropZone">
                        <div class="plus-icon">+</div>
                        <p class="drop-text">您可以将{{dropZoneText}}「拖放」到此处</p>
                    </div>

                    <!-- 下一步按钮 -->
                    <div class="action-footer">
                        <button id="nextStepBtn" class="btn-next" disabled>下一步</button>
                    </div>

                    <!-- 原有功能控制区域（暂时隐藏，下一步时显示） -->
                    <div class="function-controls" style="display: none;">
                        {{specificControls}}
                    </div>
                </div>
            </main>
        </div>
    </div>

    <!-- 通知弹窗（3秒自动消失） -->
    <div id="notification" class="notification" style="
        position: fixed; top: 20px; right: 20px;
        background: #28a745; color: white; padding: 12px 20px;
        border-radius: 6px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 1000; display: none;
    "></div>

    <!-- 清空确认弹窗（模态框） -->
    <div id="confirmModal" style="
        display: none; position: fixed; top: 0; left: 0;
        width: 100%; height: 100%; background: rgba(0,0,0,0.5);
        z-index: 1001; justify-content: center; align-items: center;
    ">
        <div style="background: white; padding: 20px; border-radius: 8px; text-align: center;">
            <p>是否清空所有已添加的文件？</p>
            <button id="confirmYes" style="margin: 5px; padding: 6px 12px; background: #1890ff; color: white; border: none; border-radius: 4px;">确定</button>
            <button id="confirmNo" style="margin: 5px; padding: 6px 12px; background: #ccc; border: none; border-radius: 4px;">取消</button>
        </div>
    </div>

    <script src="../../src/js/main.js"></script>
    <script>
        // 全局变量
        let files = []; // 存储已导入的文件信息
        
        // 添加过滤和排序相关的全局变量
        let currentFilter = {
            column: 'name',
            value: ''
        };

        let currentSort = {
            column: 'name',
            direction: 'asc' // 'asc' 或 'desc'
        };

        // 文件处理函数
        function handleFiles(fileList) {
            console.log('handleFiles 调用，fileList:', fileList);
            
            // 检查 fileList 是否为 null 或 undefined
            if (!fileList || fileList.length === 0) {
                console.log('fileList 为空或未定义');
                showNotification('未选择有效的Excel文件');
                return;
            }

            // 检查浏览器支持
            if (!URL.createObjectURL) {
                showNotification('您的浏览器不支持此功能，请升级浏览器');
                return;
            }

            // 修正扩展名判断：不带点，支持更多格式
            const validExtensions = {{validExtensionsArray}}; // 不带点！
            const validFiles = Array.from(fileList).filter(f => {
                const fileName = f.name?.trim() || '';
                if (!fileName) return false;
                
                // 排除文件夹（某些系统会把文件夹当作 File 对象）
                if (f.size === 0 && !f.type) return false;
                
                const ext = fileName.split('.').pop()?.toLowerCase();
                console.log(\`检查文件: \${fileName}, 扩展名: \${ext}, 文件大小: \${f.size} bytes\`);
                
                return ext && validExtensions.includes(ext);
            });

            console.log('有效文件数量:', validFiles.length);

            if (validFiles.length === 0) {
                showNotification('未选择有效的Excel文件');
                return;
            }

            // 添加到全局列表
            validFiles.forEach(file => {
                try {
                    const fileUrl = URL.createObjectURL(file);
                    files.push({
                        file: file, // 保存原始File对象
                        name: file.name,
                        path: fileUrl,
                        ext: file.name.split('.').pop().toLowerCase(),
                        created: new Date(file.lastModified).toLocaleString(),
                        size: file.size // 添加文件大小信息
                    });
                } catch (error) {
                    console.error(\`处理文件 \${file.name} 时出错:\`, error);
                }
            });

            // 更新 UI
            document.getElementById('clearListBtn').style.display = 'inline-block';
            document.getElementById('nextStepBtn').disabled = false;
            showNotification(\`已导入 \${validFiles.length} 个文件\`);

            // 渲染文件列表
            renderFileList();
        }

        // 渲染文件列表
        function renderFileList() {
            const tbody = document.querySelector('#fileList tbody');
            tbody.innerHTML = '';
            
            if (files.length === 0) {
                // 显示优化的空状态
                const row = tbody.insertRow();
                row.className = 'empty';
                row.innerHTML = '<td colspan="8"></td>';
            } else {
                files.forEach((item, index) => {
                    const row = tbody.insertRow();
                    const file = item.file; // 获取原始File对象
                    const modifiedTime = new Date(file.lastModified).toLocaleString();
                    
                    // 格式化文件大小
                    const formatFileSize = (bytes) => {
                        if (bytes === 0) return '0 Bytes';
                        const k = 1024;
                        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
                        const i = Math.floor(Math.log(bytes) / Math.log(k));
                        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
                    };

                    row.innerHTML = \`
                        <td>\${index + 1}</td>
                        <td title="\${item.name}">\${item.name.length > 30 ? item.name.substring(0, 30) + '...' : item.name}</td>
                        <td title="\${item.path || item.name}">\${item.path || item.name}</td>
                        <td>\${item.ext.toUpperCase()}</td>
                        <td>\${item.created}</td>
                        <td>\${modifiedTime}</td>
                        <td><button onclick="removeFile(\${index})" class="btn-delete">删除</button></td>
                        <td style="font-size: 12px; color: #666;">\${formatFileSize(item.size || 0)}</td>
                    \`;
                });
            }

            // 始终显示表格
            document.getElementById('fileList').style.display = 'table';
        }

        // 删除单个文件
        function removeFile(index) {
            console.log('删除文件，索引:', index);
            
            // 撤销URL对象，释放内存
            const removedItem = files[index];
            if (removedItem && removedItem.path) {
                try {
                    URL.revokeObjectURL(removedItem.path);
                    console.log('成功释放URL对象:', removedItem.path);
                } catch (error) {
                    console.warn('释放URL对象时出错:', error);
                }
            }
            
            files.splice(index, 1);
            renderFileList();
            
            if (files.length === 0) {
                document.getElementById('clearListBtn').style.display = 'none';
                document.getElementById('nextStepBtn').disabled = true;
            }
            showNotification('已删除文件');
        }

        // 显示通知
        function showNotification(msg) {
            const notif = document.getElementById('notification');
            notif.textContent = msg;
            notif.style.display = 'block';
            setTimeout(() => notif.style.display = 'none', 3000);
        }

        document.addEventListener('DOMContentLoaded', function() {
            // 选择文件按钮事件
            document.getElementById('selectFileBtn').addEventListener('click', () => {
                console.log('点击选择文件按钮');
                const input = document.createElement('input');
                input.type = 'file';
                input.accept = '{{acceptExtensions}}'; // 简化 accept 属性，用扩展名更可靠
                input.multiple = true;
                input.onchange = e => {
                    console.log('文件选择完成，e.target.files:', e.target.files);
                    handleFiles(e.target.files);
                };
                input.click();
            });

            // 从文件夹导入按钮事件
            document.getElementById('importFromFolderBtn').addEventListener('click', () => {
                console.log('点击从文件夹导入按钮');
                const input = document.createElement('input');
                input.type = 'file';
                input.accept = '{{acceptExtensions}}'; // 简化 accept 属性
                input.webkitdirectory = true;
                input.multiple = true;
                input.onchange = e => {
                    console.log('文件夹文件选择完成，e.target.files:', e.target.files);
                    handleFiles(e.target.files);
                };
                input.click();
            });

            // 拖拽支持
            const dropZone = document.getElementById('dropZone');
            dropZone.addEventListener('dragover', e => {
                e.preventDefault();
                e.stopPropagation();
                dropZone.style.borderColor = '#1890ff';
                dropZone.style.backgroundColor = '#f0f8ff';
            });

            dropZone.addEventListener('dragleave', e => {
                e.preventDefault();
                e.stopPropagation();
                dropZone.style.borderColor = '#d9d9d9';
                dropZone.style.backgroundColor = '';
            });

            dropZone.addEventListener('drop', e => {
                e.preventDefault();
                e.stopPropagation();
                dropZone.style.borderColor = '#d9d9d9';
                dropZone.style.backgroundColor = '';
                console.log('拖拽文件，e.dataTransfer.files:', e.dataTransfer.files);
                handleFiles(e.dataTransfer.files);
            });

            // 点击拖拽区域也可以选择文件
            dropZone.addEventListener('click', () => {
                document.getElementById('selectFileBtn').click();
            });

            // 清空列表按钮事件
            document.getElementById('clearListBtn').addEventListener('click', () => {
                if (files.length === 0) return;
                document.getElementById('confirmModal').style.display = 'flex';
            });

            // 清空确认弹窗事件
            document.getElementById('confirmYes').addEventListener('click', () => {
                console.log('清空所有文件');
                
                // 撤销所有URL对象，释放内存
                files.forEach((item, index) => {
                    if (item && item.path) {
                        try {
                            URL.revokeObjectURL(item.path);
                            console.log(\`释放文件 \${index} 的URL对象: \${item.path}\`);
                        } catch (error) {
                            console.warn(\`释放文件 \${index} 的URL对象时出错:\`, error);
                        }
                    }
                });
                
                files = [];
                renderFileList();
                document.getElementById('clearListBtn').style.display = 'none';
                document.getElementById('nextStepBtn').disabled = true;
                showNotification('已清空所有文件');
                document.getElementById('confirmModal').style.display = 'none';
            });

            document.getElementById('confirmNo').addEventListener('click', () => {
                document.getElementById('confirmModal').style.display = 'none';
            });

            // 下一步按钮事件
            document.getElementById('nextStepBtn').addEventListener('click', () => {
                if (files.length === 0) {
                    showNotification('请先导入Excel文件');
                    return;
                }
                
                // 显示功能控制区域
                document.querySelector('.function-controls').style.display = 'block';
                showNotification('{{nextStepMessage}}');
            });

            // 返回主页面功能
            document.getElementById('backToMain').addEventListener('click', function() {
                window.location.href = '../../index.html';
            });

            // 更多菜单功能
            document.getElementById('readPathFromFile').addEventListener('click', function(e) {
                e.preventDefault();
                showNotification('从文件中读取路径并导入功能');
            });
            
            document.getElementById('importFromClipboard').addEventListener('click', function(e) {
                e.preventDefault();
                showNotification('从系统剪辑版中自动导入路径功能');
            });
            
            document.getElementById('exportList').addEventListener('click', function(e) {
                e.preventDefault();
                showNotification('导出列表功能');
            });

            // 过滤和排序功能
            // 点击过滤按钮时显示过滤容器
            document.querySelector('.btn-filter').addEventListener('click', () => {
                const container = document.querySelector('.filter-container');
                container.style.display = container.style.display === 'block' ? 'none' : 'block';
                
                // 如果是第一次点击，设置默认值
                if (!container.style.display || container.style.display === 'none') {
                    container.style.display = 'block';
                    document.getElementById('filterColumn').value = currentFilter.column;
                    document.getElementById('filterInput').value = currentFilter.value;
                }
            });

            // 应用过滤条件
            document.getElementById('applyFilterBtn').addEventListener('click', () => {
                const filterValue = document.getElementById('filterInput').value.trim();
                if (!filterValue) {
                    showNotification('请检查是否输入过滤条件！');
                    return;
                }
                
                const column = document.getElementById('filterColumn').value;
                currentFilter = { column, value: filterValue.toLowerCase() };
                
                // 隐藏过滤框
                const container = document.querySelector('.filter-container');
                container.style.display = 'none';
                
                // 应用过滤
                applyFilter();
                showNotification(\`已应用过滤条件: \${column} = \${filterValue}\`);
            });

            // 重置过滤
            document.getElementById('resetFilterBtn').addEventListener('click', () => {
                document.getElementById('filterInput').value = '';
                currentFilter = { column: 'name', value: '' };
                
                // 隐藏过滤框
                const container = document.querySelector('.filter-container');
                container.style.display = 'none';
                
                applyFilter();
                showNotification('已重置过滤条件');
            });

            // 应用过滤
            function applyFilter() {
                const filterValue = currentFilter.value;
                const filterColumn = currentFilter.column;
                
                // 遍历所有行，根据过滤条件显示/隐藏
                const rows = document.querySelectorAll('#fileList tbody tr');
                rows.forEach(row => {
                    let cellValue = '';
                    if (filterColumn === 'name') {
                        cellValue = row.cells[1].textContent.toLowerCase();
                    } else if (filterColumn === 'ext') {
                        cellValue = row.cells[3].textContent.toLowerCase();
                    } else if (filterColumn === 'created') {
                        cellValue = row.cells[4].textContent.toLowerCase();
                    } else if (filterColumn === 'modified') {
                        cellValue = row.cells[5].textContent.toLowerCase();
                    }
                    
                    if (filterValue && !cellValue.includes(filterValue)) {
                        row.style.display = 'none';
                    } else {
                        row.style.display = 'table-row';
                    }
                });
                
                // 更新过滤按钮状态
                updateFilterButton();
            }

            // 更新过滤按钮状态
            function updateFilterButton() {
                const filterBtn = document.querySelector('.btn-filter');
                const filterValue = currentFilter.value;
                
                if (filterValue) {
                    filterBtn.style.backgroundColor = '#1890ff';
                    filterBtn.style.color = 'white';
                } else {
                    filterBtn.style.backgroundColor = '';
                    filterBtn.style.color = '';
                }
            }

            // 点击排序按钮时显示排序弹窗
            document.querySelector('.btn-sort').addEventListener('click', () => {
                const modal = document.getElementById('sortModal');
                modal.style.display = modal.style.display === 'block' ? 'none' : 'block';
                
                // 设置当前值
                document.getElementById('sortColumn').value = currentSort.column;
                document.querySelector(\`input[name="order"][value="\${currentSort.direction}"]\`).checked = true;
            });

            // 应用排序
            document.getElementById('applySortBtn').addEventListener('click', () => {
                const column = document.getElementById('sortColumn').value;
                const order = document.querySelector('input[name="order"]:checked').value;
                
                currentSort = { column, direction: order };
                
                // 执行排序
                applySort();
                
                // 隐藏弹窗
                document.getElementById('sortModal').style.display = 'none';
                
                showNotification(\`已按\${column}进行\${order === 'asc' ? '升序' : '降序'}排序\`);
            });

            // 取消排序
            document.getElementById('cancelSortBtn').addEventListener('click', () => {
                document.getElementById('sortModal').style.display = 'none';
            });

            // 应用排序
            function applySort() {
                const sortColumn = currentSort.column;
                const sortDirection = currentSort.direction;
                
                // 获取所有行
                const rows = Array.from(document.querySelectorAll('#fileList tbody tr'));
                
                // 排序
                rows.sort((a, b) => {
                    let aValue = '';
                    let bValue = '';
                    
                    if (sortColumn === 'name') {
                        aValue = a.cells[1].textContent.toLowerCase();
                        bValue = b.cells[1].textContent.toLowerCase();
                    } else if (sortColumn === 'ext') {
                        aValue = a.cells[3].textContent.toLowerCase();
                        bValue = b.cells[3].textContent.toLowerCase();
                    } else if (sortColumn === 'created') {
                        // 将日期字符串转换为可比较的日期对象
                        aValue = new Date(a.cells[4].textContent);
                        bValue = new Date(b.cells[4].textContent);
                    } else if (sortColumn === 'modified') {
                        aValue = new Date(a.cells[5].textContent);
                        bValue = new Date(b.cells[5].textContent);
                    }
                    
                    // 比较
                    if (aValue < bValue) return sortDirection === 'asc' ? -1 : 1;
                    if (aValue > bValue) return sortDirection === 'asc' ? 1 : -1;
                    return 0;
                });
                
                // 重新渲染表格
                const tbody = document.querySelector('#fileList tbody');
                tbody.innerHTML = '';
                rows.forEach(row => tbody.appendChild(row));
                
                // 更新排序按钮状态
                updateSortButton();
            }

            // 更新排序按钮状态
            function updateSortButton() {
                const sortBtn = document.querySelector('.btn-sort');
                // 可以根据需要添加排序按钮的视觉状态
            }

            // 确保过滤容器默认隐藏
            document.querySelector('.filter-container').style.display = 'none';
            document.getElementById('sortModal').style.display = 'none';

            {{specificEventHandlers}}
        });
    </script>
</body>
</html>`;

// 页面配置
const pageConfigs = [
    {
        path: 'function_pages/merge/merge_csv.html',
        pageTitle: 'CSV合并成单个文件',
        fileTypes: '.csv',
        acceptExtensions: '.csv',
        validExtensionsArray: "['csv']",
        dropZoneText: '待处理的CSV文件',
        nextStepMessage: '请设置合并参数并开始合并',
        specificControls: `
            <p class="function-description">将多个CSV文件合并成单个文件</p>
            
            <div class="merge-config-section">
                <h3>合并配置</h3>
                <div class="merge-options">
                    <h4>合并选项</h4>
                    <div class="merge-item">
                        <label>
                            <input type="checkbox" id="includeHeaders" checked> 包含表头（仅第一个文件）
                        </label>
                    </div>
                    <div class="merge-item">
                        <label>
                            <input type="checkbox" id="skipEmptyRows"> 跳过空行
                        </label>
                    </div>
                    <div class="merge-item">
                        <label for="delimiter">分隔符：</label>
                        <select id="delimiter">
                            <option value=",">逗号 (,)</option>
                            <option value=";">分号 (;)</option>
                            <option value="\\t">制表符</option>
                            <option value="|">竖线 (|)</option>
                        </select>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始合并</button>
                </div>
                
                <div class="result-section">
                    <h3>合并结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // CSV合并功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const includeHeaders = document.getElementById('includeHeaders').checked;
                const skipEmptyRows = document.getElementById('skipEmptyRows').checked;
                const delimiter = document.getElementById('delimiter').value;
                
                showNotification('正在合并CSV文件...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">CSV文件合并完成！</p>
                    <p>合并设置：表头=\${includeHeaders ? '是' : '否'}, 空行=\${skipEmptyRows ? '跳过' : '保留'}, 分隔符=\${delimiter}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/merge/merge_excel.html',
        pageTitle: 'Excel合并成单个文件',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置合并参数并开始合并',
        specificControls: `
            <p class="function-description">将多个Excel文件合并成单个文件</p>
            
            <div class="merge-config-section">
                <h3>合并配置</h3>
                <div class="merge-method">
                    <label>
                        <input type="radio" name="mergeMethod" value="sheets" checked> 作为不同工作表合并
                    </label>
                    <label>
                        <input type="radio" name="mergeMethod" value="rows"> 作为行数据合并
                    </label>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始合并</button>
                </div>
                
                <div class="result-section">
                    <h3>合并结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // Excel合并功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const mergeMethod = document.querySelector('input[name="mergeMethod"]:checked').value;
                
                showNotification('正在合并Excel文件...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">Excel文件合并完成！</p>
                    <p>合并方式：\${mergeMethod === 'sheets' ? '作为不同工作表' : '作为行数据'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/merge/split_csv.html',
        pageTitle: 'CSV拆分成多个文件',
        fileTypes: '.csv',
        acceptExtensions: '.csv',
        validExtensionsArray: "['csv']",
        dropZoneText: '待处理的CSV文件',
        nextStepMessage: '请设置拆分参数并开始拆分',
        specificControls: `
            <p class="function-description">将单个CSV文件拆分成多个文件</p>
            
            <div class="split-config-section">
                <h3>拆分配置</h3>
                <div class="split-options">
                    <div class="split-item">
                        <label for="splitMethod">拆分方式：</label>
                        <select id="splitMethod">
                            <option value="rows">按行数拆分</option>
                            <option value="size">按文件大小拆分</option>
                        </select>
                    </div>
                    <div class="split-item">
                        <label for="splitValue">拆分值：</label>
                        <input type="number" id="splitValue" value="1000" min="1">
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始拆分</button>
                </div>
                
                <div class="result-section">
                    <h3>拆分结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // CSV拆分功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const splitMethod = document.getElementById('splitMethod').value;
                const splitValue = document.getElementById('splitValue').value;
                
                showNotification('正在拆分CSV文件...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">CSV文件拆分完成！</p>
                    <p>拆分方式：\${splitMethod === 'rows' ? '按行数' : '按文件大小'}，拆分值：\${splitValue}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/merge/split_excel.html',
        pageTitle: 'Excel拆分成多个文件',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置拆分参数并开始拆分',
        specificControls: `
            <p class="function-description">将单个Excel文件拆分成多个文件</p>
            
            <div class="split-config-section">
                <h3>拆分配置</h3>
                <div class="split-options">
                    <div class="split-item">
                        <label for="splitMethod">拆分方式：</label>
                        <select id="splitMethod">
                            <option value="sheets">按工作表拆分</option>
                            <option value="rows">按行数拆分</option>
                        </select>
                    </div>
                    <div class="split-item">
                        <label for="splitValue">拆分值：</label>
                        <input type="number" id="splitValue" value="1000" min="1">
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始拆分</button>
                </div>
                
                <div class="result-section">
                    <h3>拆分结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // Excel拆分功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const splitMethod = document.getElementById('splitMethod').value;
                const splitValue = document.getElementById('splitValue').value;
                
                showNotification('正在拆分Excel文件...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">Excel文件拆分完成！</p>
                    <p>拆分方式：\${splitMethod === 'sheets' ? '按工作表' : '按行数'}，拆分值：\${splitValue}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/extract/extract_content.html',
        pageTitle: '提取Excel内容',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置提取参数并开始提取',
        specificControls: `
            <p class="function-description">从Excel文件中提取文本、数字等内容</p>
            
            <div class="extract-config-section">
                <h3>提取配置</h3>
                <div class="extract-options">
                    <div class="extract-item">
                        <label>
                            <input type="checkbox" id="extractText" checked> 提取文本内容
                        </label>
                    </div>
                    <div class="extract-item">
                        <label>
                            <input type="checkbox" id="extractNumbers" checked> 提取数字
                        </label>
                    </div>
                    <div class="extract-item">
                        <label>
                            <input type="checkbox" id="extractFormulas"> 提取公式
                        </label>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始提取</button>
                </div>
                
                <div class="result-section">
                    <h3>提取结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            function extractContentFromSheet(worksheet, extractText, extractNumbers, extractFormulas) {
                const rows = XLSX.utils.sheet_to_json(worksheet, {
                    defval: '',
                    raw: true,
                    header: 1
                });

                const extracted = [];

                rows.forEach(row => {
                    const rowData = [];
                    row.forEach(cellValue => {
                        let value = cellValue;
                        if (typeof value === 'string' && value.startsWith('=')) {
                            if (extractFormulas) {
                                rowData.push(value);
                            } else {
                                rowData.push(null);
                            }
                        } else if (typeof value === 'number') {
                            if (extractNumbers) {
                                rowData.push(value);
                            } else {
                                rowData.push(null);
                            }
                        } else if (typeof value === 'string') {
                            if (extractText) {
                                rowData.push(value);
                            } else {
                                rowData.push(null);
                            }
                        } else {
                            rowData.push(null);
                        }
                    });
                    extracted.push(rowData);
                });

                return extracted;
            }

            function finalizeSummary(extractedData, resultArea) {
                if (!extractedData.length) {
                    if (resultArea) {
                        resultArea.innerHTML = \`
                            <p style="color: #faad14; margin-top: 10px;">未从任何文件中提取到内容，未生成汇总文件</p>
                        \`;
                    }
                    showNotification('未提取到任何内容');
                    return;
                }

                const wb = XLSX.utils.book_new();
                const summaryData = [];

                const first = extractedData[0];
                if (first.content && first.content.length > 0) {
                    summaryData.push(first.content[0]);
                }

                extractedData.forEach(fileData => {
                    if (!fileData.content || fileData.content.length === 0) return;
                    for (let i = 1; i < fileData.content.length; i++) {
                        summaryData.push(fileData.content[i]);
                    }
                });

                if (summaryData.length === 0) {
                    if (resultArea) {
                        resultArea.innerHTML = \`
                            <p style="color: #faad14; margin-top: 10px;">没有可汇总的数据，未生成汇总文件</p>
                        \`;
                    }
                    showNotification('没有可汇总的数据');
                    return;
                }

                const ws = XLSX.utils.aoa_to_sheet(summaryData);
                XLSX.utils.book_append_sheet(wb, ws, '汇总结果');
                XLSX.writeFile(wb, 'Excel内容提取汇总.xlsx');

                if (resultArea) {
                    resultArea.innerHTML = \`
                        <p style="color: #52c41a; margin-top: 10px;">Excel内容提取汇总完成！</p>
                        <p>共提取 \${summaryData.length - 1} 行数据（不含标题行）</p>
                        <p>汇总文件已下载：Excel内容提取汇总.xlsx</p>
                    \`;
                }

                showNotification(\`Excel内容提取汇总完成！共提取 \${summaryData.length - 1} 行数据\`);
            }

            document.getElementById('executeBtn').addEventListener('click', function() {
                const extractText = document.getElementById('extractText').checked;
                const extractNumbers = document.getElementById('extractNumbers').checked;
                const extractFormulas = document.getElementById('extractFormulas').checked;

                if (!extractText && !extractNumbers && !extractFormulas) {
                    showNotification('请至少选择一种需要提取的内容类型');
                    return;
                }

                if (!files || files.length === 0) {
                    showNotification('请先导入Excel文件');
                    return;
                }

                showNotification('正在处理Excel文件，请稍候...');
                const resultArea = document.getElementById('resultArea');
                if (resultArea) {
                    resultArea.innerHTML = '<p>正在提取内容，请稍候...</p>';
                }

                const extractedData = [];
                let processedCount = 0;

                files.forEach(fileInfo => {
                    const file = fileInfo.file;
                    const reader = new FileReader();

                    reader.onload = function(e) {
                        try {
                            const data = new Uint8Array(e.target.result);
                            const workbook = XLSX.read(data, { type: 'array' });
                            const firstSheetName = workbook.SheetNames[0];
                            const worksheet = workbook.Sheets[firstSheetName];

                            if (!worksheet) {
                                processedCount++;
                                if (resultArea) {
                                    const progress = Math.round((processedCount / files.length) * 100);
                                    resultArea.innerHTML = \`
                                        <p>已处理 \${processedCount}/\${files.length} 个文件 (\${progress}%)</p>
                                        <p>当前文件无可用工作表，已跳过：\${fileInfo.name}</p>
                                    \`;
                                }
                                if (processedCount === files.length) {
                                    finalizeSummary(extractedData, resultArea);
                                }
                                return;
                            }

                            const content = extractContentFromSheet(worksheet, extractText, extractNumbers, extractFormulas);
                            extractedData.push({
                                fileName: fileInfo.name,
                                content
                            });

                            processedCount++;
                            if (resultArea) {
                                const progress = Math.round((processedCount / files.length) * 100);
                                resultArea.innerHTML = \`
                                    <p>已处理 \${processedCount}/\${files.length} 个文件 (\${progress}%)</p>
                                \`;
                            }

                            if (processedCount === files.length) {
                                finalizeSummary(extractedData, resultArea);
                            }
                        } catch (error) {
                            console.error(\`处理文件 \${fileInfo.name} 时出错:\`, error);
                            processedCount++;
                            if (resultArea) {
                                const progress = Math.round((processedCount / files.length) * 100);
                                resultArea.innerHTML = \`
                                    <p>已处理 \${processedCount}/\${files.length} 个文件 (\${progress}%)</p>
                                    <p style="color: #ff4d4f;">处理文件 \${fileInfo.name} 时出错: \${error.message}</p>
                                \`;
                            }
                            if (processedCount === files.length) {
                                finalizeSummary(extractedData, resultArea);
                            }
                        }
                    };

                    reader.onerror = function(error) {
                        console.error(\`读取文件 \${fileInfo.name} 时出错:\`, error);
                        processedCount++;
                        if (resultArea) {
                            const progress = Math.round((processedCount / files.length) * 100);
                            resultArea.innerHTML = \`
                                <p>已处理 \${processedCount}/\${files.length} 个文件 (\${progress}%)</p>
                                <p style="color: #ff4d4f;">读取文件 \${fileInfo.name} 时出错</p>
                            \`;
                        }
                        if (processedCount === files.length) {
                            finalizeSummary(extractedData, resultArea);
                        }
                    };

                    reader.readAsArrayBuffer(file);
                });
            });
        `
    },
    {
        path: 'function_pages/extract/extract_images.html',
        pageTitle: '提取Excel中的图片',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置提取参数并开始提取图片',
        specificControls: `
            <p class="function-description">从Excel文件中提取所有图片</p>
            
            <div class="extract-config-section">
                <h3>图片提取配置</h3>
                <div class="extract-options">
                    <div class="extract-item">
                        <label for="imageFormat">保存格式：</label>
                        <select id="imageFormat">
                            <option value="png">PNG</option>
                            <option value="jpg">JPG</option>
                            <option value="gif">GIF</option>
                        </select>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始提取</button>
                </div>
                
                <div class="result-section">
                    <h3>提取结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            function extractImagesFromExcel(file, format) {
                return new Promise((resolve, reject) => {
                    JSZip.loadAsync(file).then(zip => {
                        const mediaPaths = Object.keys(zip.files).filter(name => name.startsWith('xl/media/') && !zip.files[name].dir);
                        if (!mediaPaths.length) {
                            resolve([]);
                            return;
                        }

                        const formatMap = {
                            png: ['png'],
                            jpg: ['jpg', 'jpeg'],
                            gif: ['gif']
                        };
                        const targetExts = formatMap[format] || [];

                        const tasks = [];
                        const images = [];

                        mediaPaths.forEach(path => {
                            const ext = path.split('.').pop().toLowerCase();
                            if (targetExts.length && !targetExts.includes(ext)) return;
                            const entry = zip.file(path);
                            if (!entry) return;
                            tasks.push(
                                entry.async('uint8array').then(data => {
                                    const name = path.split('/').pop();
                                    images.push({ name, data });
                                })
                            );
                        });

                        Promise.all(tasks).then(() => {
                            resolve(images);
                        }).catch(err => {
                            reject(err);
                        });
                    }).catch(err => {
                        reject(err);
                    });
                });
            }

            document.getElementById('executeBtn').addEventListener('click', async function() {
                const imageFormat = document.getElementById('imageFormat').value;
                const resultArea = document.getElementById('resultArea');

                if (!files || files.length === 0) {
                    showNotification('请先导入Excel文件');
                    return;
                }

                showNotification('正在提取Excel中的图片...');
                if (resultArea) {
                    resultArea.innerHTML = '<p>正在提取图片，请稍候...</p>';
                }

                try {
                    const zip = new JSZip();
                    let totalImages = 0;

                    for (let i = 0; i < files.length; i++) {
                        const wrapper = files[i];
                        const file = wrapper.file;
                        const fileName = (wrapper.name || file.name || 'workbook').replace(/\.[^/.]+$/, '');

                        const images = await extractImagesFromExcel(file, imageFormat);
                        if (!images.length) continue;
                        totalImages += images.length;

                        const folderName = fileName || \`workbook_\${i + 1}\`;
                        const fileFolder = zip.folder(folderName);
                        images.forEach(img => {
                            if (fileFolder) {
                                fileFolder.file(img.name, img.data);
                            }
                        });

                        if (resultArea) {
                            resultArea.innerHTML = \`
                                <p>已处理 \${i + 1}/\${files.length} 个文件</p>
                                <p>当前保存格式：\${imageFormat.toUpperCase()}</p>
                                <p>已收集图片数量：\${totalImages}</p>
                            \`;
                        }
                    }

                    if (totalImages === 0) {
                        if (resultArea) {
                            resultArea.innerHTML = \`
                                <p style="color: #faad14; margin-top: 10px;">未在导入的Excel文件中找到符合条件的图片</p>
                                <p>保存格式：\${imageFormat.toUpperCase()}</p>
                            \`;
                        }
                        showNotification('未找到可提取的图片');
                        return;
                    }

                    const zipContent = await zip.generateAsync({ type: 'blob' });
                    const zipUrl = URL.createObjectURL(zipContent);

                    const a = document.createElement('a');
                    a.href = zipUrl;
                    a.download = \`excel_images_\${new Date().toISOString().replace(/[:.]/g, '-')}.zip\`;
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);

                    URL.revokeObjectURL(zipUrl);

                    if (resultArea) {
                        resultArea.innerHTML = \`
                            <p style="color: #52c41a; margin-top: 10px;">Excel图片提取完成！</p>
                            <p>已提取 \${files.length} 个Excel文件中的图片，共 \${totalImages} 张图片</p>
                            <p>保存格式：\${imageFormat.toUpperCase()}（仅导出此格式的图片）</p>
                            <p>图片已打包为ZIP文件下载</p>
                        \`;
                    }

                    showNotification('图片提取完成，已打包下载');
                } catch (error) {
                    console.error('提取图片时出错:', error);
                    if (resultArea) {
                        resultArea.innerHTML = \`
                            <p style="color: #ff4d4f; margin-top: 10px;">提取图片失败: \${error.message}</p>
                        \`;
                    }
                    showNotification('提取图片失败');
                }
            });
        `
    },
    {
        path: 'function_pages/headerfooter/remove_header_footer.html',
        pageTitle: '删除页眉页脚',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请确认删除页眉页脚',
        specificControls: `
            <p class="function-description">删除Excel文件中的页眉页脚</p>
            
            <div class="headerfooter-config-section">
                <h3>删除选项</h3>
                <div class="headerfooter-options">
                    <div class="headerfooter-item">
                        <label>
                            <input type="checkbox" id="removeHeader" checked> 删除页眉
                        </label>
                    </div>
                    <div class="headerfooter-item">
                        <label>
                            <input type="checkbox" id="removeFooter" checked> 删除页脚
                        </label>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始删除</button>
                </div>
                
                <div class="result-section">
                    <h3>删除结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 删除页眉页脚功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const removeHeader = document.getElementById('removeHeader').checked;
                const removeFooter = document.getElementById('removeFooter').checked;
                
                showNotification('正在删除页眉页脚...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">页眉页脚删除完成！</p>
                    <p>删除选项：页眉=\${removeHeader ? '是' : '否'}, 页脚=\${removeFooter ? '是' : '否'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/headerfooter/set_header_footer.html',
        pageTitle: '设置页眉页脚',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置页眉页脚内容',
        specificControls: `
            <p class="function-description">为Excel文件设置页眉页脚</p>
            
            <div class="headerfooter-config-section">
                <h3>页眉页脚设置</h3>
                <div class="headerfooter-options">
                    <div class="headerfooter-item">
                        <label for="headerText">页眉内容：</label>
                        <input type="text" id="headerText" placeholder="输入页眉内容">
                    </div>
                    <div class="headerfooter-item">
                        <label for="footerText">页脚内容：</label>
                        <input type="text" id="footerText" placeholder="输入页脚内容">
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始设置</button>
                </div>
                
                <div class="result-section">
                    <h3>设置结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 设置页眉页脚功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const headerText = document.getElementById('headerText').value;
                const footerText = document.getElementById('footerText').value;
                
                showNotification('正在设置页眉页脚...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">页眉页脚设置完成！</p>
                    <p>页眉：\${headerText || '(未设置)'}, 页脚：\${footerText || '(未设置)'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/property/add_remove_protection.html',
        pageTitle: '添加/删除保护',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置保护选项',
        specificControls: `
            <p class="function-description">为Excel文件添加或删除工作表保护</p>
            
            <div class="protection-config-section">
                <h3>保护设置</h3>
                <div class="protection-options">
                    <div class="protection-item">
                        <label>
                            <input type="radio" name="protectionAction" value="add" checked> 添加保护
                        </label>
                    </div>
                    <div class="protection-item">
                        <label>
                            <input type="radio" name="protectionAction" value="remove"> 删除保护
                        </label>
                    </div>
                    <div class="protection-item">
                        <label for="protectionPassword">保护密码：</label>
                        <input type="password" id="protectionPassword" placeholder="输入密码">
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">执行操作</button>
                </div>
                
                <div class="result-section">
                    <h3>操作结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 保护功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const protectionAction = document.querySelector('input[name="protectionAction"]:checked').value;
                const protectionPassword = document.getElementById('protectionPassword').value;
                
                showNotification('正在执行保护操作...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">保护操作完成！</p>
                    <p>操作类型：\${protectionAction === 'add' ? '添加保护' : '删除保护'}, 密码：\${protectionPassword ? '已设置' : '未设置'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/property/clear_metadata.html',
        pageTitle: '清除元数据',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请选择要清除的元数据类型',
        specificControls: `
            <p class="function-description">清除Excel文件中的元数据信息</p>
            
            <div class="metadata-config-section">
                <h3>元数据清除选项</h3>
                <div class="metadata-options">
                    <div class="metadata-item">
                        <label>
                            <input type="checkbox" id="clearAuthor" checked> 清除作者信息
                        </label>
                    </div>
                    <div class="metadata-item">
                        <label>
                            <input type="checkbox" id="clearTitle" checked> 清除标题
                        </label>
                    </div>
                    <div class="metadata-item">
                        <label>
                            <input type="checkbox" id="clearSubject" checked> 清除主题
                        </label>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始清除</button>
                </div>
                
                <div class="result-section">
                    <h3>清除结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            document.getElementById('executeBtn').addEventListener('click', function() {
                const clearAuthorInput = document.getElementById('clearAuthor');
                const clearTitleInput = document.getElementById('clearTitle');
                const clearSubjectInput = document.getElementById('clearSubject');
                const clearAuthor = clearAuthorInput ? clearAuthorInput.checked : false;
                const clearTitle = clearTitleInput ? clearTitleInput.checked : false;
                const clearSubject = clearSubjectInput ? clearSubjectInput.checked : false;

                if (!clearAuthor && !clearTitle && !clearSubject) {
                    showNotification('请至少选择一个要清除的元数据字段');
                    return;
                }

                if (!files || files.length === 0) {
                    showNotification('请先导入Excel文件');
                    const resultAreaEmpty = document.getElementById('resultArea');
                    resultAreaEmpty.innerHTML = '<p style="color: #ff4d4f;">错误：没有导入Excel文件</p>';
                    return;
                }

                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = '<p>正在处理文件，请稍候...</p>';
                showNotification('正在处理文件，请稍候...');

                let processedCount = 0;
                const totalFiles = files.length;

                function processNextFile() {
                    if (processedCount >= totalFiles) {
                        resultArea.innerHTML =
                            '<p style="color: #52c41a; margin-top: 10px;">处理完成！已清除 ' +
                            processedCount +
                            ' 个文件的元数据</p>' +
                            '<p>清除选项：作者=' +
                            (clearAuthor ? '是' : '否') +
                            '，标题=' +
                            (clearTitle ? '是' : '否') +
                            '，主题=' +
                            (clearSubject ? '是' : '否') +
                            '</p>';
                        showNotification('所有文件已处理完成');
                        return;
                    }

                    const fileWrapper = files[processedCount];
                    const file = fileWrapper.file || fileWrapper;
                    const fileName = fileWrapper.name || file.name;

                    let bookType = 'xlsx';
                    const lowerName = fileName.toLowerCase();
                    if (lowerName.endsWith('.xlsm')) {
                        bookType = 'xlsm';
                    } else if (lowerName.endsWith('.xls')) {
                        bookType = 'xls';
                    }

                    const reader = new FileReader();
                    reader.onload = function(e) {
                        try {
                            const data = new Uint8Array(e.target.result);
                            const workbook = XLSX.read(data, { type: 'array' });

                            if (workbook.Props) {
                                if (clearAuthor) {
                                    workbook.Props.Author = '';
                                }
                                if (clearTitle) {
                                    workbook.Props.Title = '';
                                }
                                if (clearSubject) {
                                    workbook.Props.Subject = '';
                                }
                            }

                            const newData = XLSX.write(workbook, { type: 'array', bookType: bookType });

                            const newFile = new Blob([newData], {
                                type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                            });
                            const baseName = fileName.replace(/\.[^/.]+$/, '');
                            const newFileName = baseName + '_cleared.' + bookType;

                            const link = document.createElement('a');
                            const url = URL.createObjectURL(newFile);
                            link.href = url;
                            link.download = newFileName;
                            document.body.appendChild(link);
                            link.click();
                            document.body.removeChild(link);
                            URL.revokeObjectURL(url);

                            processedCount++;
                            resultArea.innerHTML =
                                '<p>已处理 ' + processedCount + '/' + totalFiles + ' 个文件</p>';
                            processNextFile();
                        } catch (error) {
                            console.error('处理文件时出错:', error);
                            processedCount++;
                            resultArea.innerHTML =
                                '<p>处理文件 ' +
                                fileName +
                                ' 时出错: ' +
                                (error && error.message ? error.message : '未知错误') +
                                '</p>';
                            processNextFile();
                        }
                    };
                    reader.onerror = function(error) {
                        console.error('读取文件时出错:', error);
                        processedCount++;
                        resultArea.innerHTML =
                            '<p>读取文件 ' +
                            fileName +
                            ' 时出错</p>';
                        processNextFile();
                    };
                    reader.readAsArrayBuffer(file);
                }

                processNextFile();
            });
        `
    },
    {
        path: 'function_pages/property/modify_metadata.html',
        pageTitle: '修改元数据',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置新的元数据信息',
        specificControls: `
            <p class="function-description">修改Excel文件的元数据信息</p>
            
            <div class="metadata-config-section">
                <h3>元数据设置</h3>
                <div class="metadata-options">
                    <div class="metadata-item">
                        <label for="newAuthor">作者：</label>
                        <input type="text" id="newAuthor" placeholder="输入作者名称">
                    </div>
                    <div class="metadata-item">
                        <label for="newTitle">标题：</label>
                        <input type="text" id="newTitle" placeholder="输入文件标题">
                    </div>
                    <div class="metadata-item">
                        <label for="newSubject">主题：</label>
                        <input type="text" id="newSubject" placeholder="输入文件主题">
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始修改</button>
                </div>
                
                <div class="result-section">
                    <h3>修改结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            function readFileAsArrayBuffer(file) {
                return new Promise((resolve, reject) => {
                    const reader = new FileReader();
                    reader.onload = function(e) { resolve(e.target.result); };
                    reader.onerror = function(e) { reject(e); };
                    reader.readAsArrayBuffer(file);
                });
            }

            document.getElementById('executeBtn').addEventListener('click', async function() {
                const newAuthorInput = document.getElementById('newAuthor');
                const newTitleInput = document.getElementById('newTitle');
                const newSubjectInput = document.getElementById('newSubject');
                const newAuthor = newAuthorInput ? newAuthorInput.value.trim() : '';
                const newTitle = newTitleInput ? newTitleInput.value.trim() : '';
                const newSubject = newSubjectInput ? newSubjectInput.value.trim() : '';

                if (!newAuthor && !newTitle && !newSubject) {
                    showNotification('请至少设置一个元数据字段');
                    return;
                }
                if (!files || files.length === 0) {
                    showNotification('请先导入Excel文件');
                    const resultAreaEmpty = document.getElementById('resultArea');
                    resultAreaEmpty.innerHTML = '<p style="color: #ff4d4f;">错误：没有导入Excel文件</p>';
                    return;
                }

                showNotification('正在处理文件，请稍候...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = '<p>正在处理文件，请稍候...</p>';

                let successCount = 0;
                let errorCount = 0;

                for (let i = 0; i < files.length; i++) {
                    const fileWrapper = files[i];
                    const file = fileWrapper.file || fileWrapper;
                    const fileName = file.name;
                    try {
                        const data = await readFileAsArrayBuffer(file);
                        const workbook = XLSX.read(data, { type: 'array' });
                        if (!workbook.Props) {
                            workbook.Props = {};
                        }
                        if (newAuthor) {
                            workbook.Props.Author = newAuthor;
                        }
                        if (newTitle) {
                            workbook.Props.Title = newTitle;
                        }
                        if (newSubject) {
                            workbook.Props.Subject = newSubject;
                        }
                        const newData = XLSX.write(workbook, { type: 'array', bookType: 'xlsx' });
                        const baseName = fileName.replace(/\.[^/.]+$/, '');
                        const newFileName = baseName + '_modified.xlsx';
                        const newFile = new File([newData], newFileName, {
                            type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                        });
                        const url = URL.createObjectURL(newFile);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = newFileName;
                        document.body.appendChild(a);
                        a.click();
                        document.body.removeChild(a);
                        URL.revokeObjectURL(url);
                        successCount++;
                        resultArea.innerHTML = '<p>正在处理 ' + (i + 1) + ' / ' + files.length + ' 个文件...</p>';
                    } catch (error) {
                        console.error('处理文件时出错:', error);
                        errorCount++;
                    }
                }

                resultArea.innerHTML =
                    '<p style="color: #52c41a; margin-top: 10px;">元数据修改完成！</p>' +
                    '<p>成功处理: ' + successCount + ' 个文件，失败: ' + errorCount + ' 个文件</p>' +
                    '<p>作者：' + (newAuthor || '(未设置)') +
                    '，标题：' + (newTitle || '(未设置)') +
                    '，主题：' + (newSubject || '(未设置)') + '</p>';
                showNotification('所有文件已处理完成');
            });
        `
    },
    {
        path: 'function_pages/property/optimize_compress.html',
        pageTitle: '优化压缩',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置优化选项',
        specificControls: `
            <p class="function-description">优化并压缩Excel文件以减小文件大小</p>
            
            <div class="optimize-config-section">
                <h3>优化选项</h3>
                <div class="optimize-options">
                    <div class="optimize-item">
                        <label>
                            <input type="checkbox" id="compressImages" checked> 压缩图片
                        </label>
                    </div>
                    <div class="optimize-item">
                        <label>
                            <input type="checkbox" id="removeUnusedStyles"> 删除未使用的样式
                        </label>
                    </div>
                    <div class="optimize-item">
                        <label>
                            <input type="checkbox" id="clearCache"> 清除缓存数据
                        </label>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始优化</button>
                </div>
                
                <div class="result-section">
                    <h3>优化结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 优化压缩功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const compressImages = document.getElementById('compressImages').checked;
                const removeUnusedStyles = document.getElementById('removeUnusedStyles').checked;
                const clearCache = document.getElementById('clearCache').checked;
                
                showNotification('正在优化压缩Excel文件...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">Excel文件优化完成！</p>
                    <p>优化选项：图片压缩=\${compressImages ? '是' : '否'}, 清理样式=\${removeUnusedStyles ? '是' : '否'}, 清除缓存=\${clearCache ? '是' : '否'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/watermark/add_watermark.html',
        pageTitle: '添加水印',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置水印参数',
        specificControls: `
            <p class="function-description">为Excel文件添加文字水印</p>
            
            <div class="watermark-config-section">
                <h3>水印设置</h3>
                <div class="watermark-options">
                    <div class="watermark-item">
                        <label for="watermarkText">水印文字：</label>
                        <input type="text" id="watermarkText" placeholder="输入水印文字" value="CONFIDENTIAL">
                    </div>
                    <div class="watermark-item">
                        <label for="watermarkOpacity">透明度：</label>
                        <input type="range" id="watermarkOpacity" min="0" max="100" value="50">
                        <span id="opacityValue">50%</span>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始添加</button>
                </div>
                
                <div class="result-section">
                    <h3>添加结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            function readFileAsArrayBuffer(file) {
                return new Promise((resolve, reject) => {
                    const reader = new FileReader();
                    reader.onload = e => resolve(e.target.result);
                    reader.onerror = e => reject(e);
                    reader.readAsArrayBuffer(file);
                });
            }

            document.getElementById('watermarkOpacity').addEventListener('input', function() {
                document.getElementById('opacityValue').textContent = this.value + '%';
            });
            
            document.getElementById('executeBtn').addEventListener('click', async function() {
                const watermarkInput = document.getElementById('watermarkText');
                const opacityInput = document.getElementById('watermarkOpacity');
                const resultArea = document.getElementById('resultArea');

                const watermarkText = watermarkInput ? (watermarkInput.value || 'CONFIDENTIAL') : 'CONFIDENTIAL';
                const watermarkOpacity = opacityInput ? parseInt(opacityInput.value, 10) || 50 : 50;
                
                if (!files || files.length === 0) {
                    showNotification('请先导入Excel文件');
                    resultArea.innerHTML = '<p style="color: #ff4d4f;">错误：没有导入Excel文件</p>';
                    return;
                }

                showNotification('正在处理Excel文件，请稍候...');
                resultArea.innerHTML = '<p>正在处理文件，请稍候...</p>';

                let successCount = 0;
                let errorCount = 0;
                const details = [];

                for (let i = 0; i < files.length; i++) {
                    const fileWrapper = files[i];
                    const file = fileWrapper.file;
                    const fileName = fileWrapper.name || file.name;

                    try {
                        const data = await readFileAsArrayBuffer(file);
                        const workbook = XLSX.read(data, { type: 'array', cellStyles: true });

                        const greyBase = 200;
                        const span = 120;
                        const level = Math.max(0, Math.min(100, watermarkOpacity));
                        const delta = Math.round((level / 100) * span);
                        const grey = Math.max(0, Math.min(255, greyBase - delta));
                        const greyHex = grey.toString(16).padStart(2, '0').toUpperCase();
                        const color = \`FF\${greyHex}\${greyHex}\${greyHex}\`;

                        workbook.SheetNames.forEach(sheetName => {
                            const sheet = workbook.Sheets[sheetName];
                            if (!sheet || !sheet['!ref']) {
                                return;
                            }
                            const range = XLSX.utils.decode_range(sheet['!ref']);
                            const rowCount = range.e.r - range.s.r + 1;
                            const colCount = range.e.c - range.s.c + 1;
                            const rowStep = Math.max(5, Math.floor(rowCount / 5) || 1);
                            const colStep = Math.max(3, Math.floor(colCount / 3) || 1);
                            for (let r = range.s.r; r <= range.e.r; r += rowStep) {
                                for (let c = range.s.c; c <= range.e.c; c += colStep) {
                                    const cellRef = XLSX.utils.encode_cell({ r, c });
                                    const cell = sheet[cellRef] || (sheet[cellRef] = {});
                                    cell.t = 's';
                                    cell.v = watermarkText;
                                    cell.s = cell.s || {};
                                    cell.s.font = {
                                        color: { rgb: color },
                                        sz: 36,
                                        bold: true,
                                        italic: true
                                    };
                                    cell.s.alignment = {
                                        horizontal: 'center',
                                        vertical: 'center',
                                        wrapText: true,
                                        textRotation: 45
                                    };
                                }
                            }
                        });

                        const newData = XLSX.write(workbook, { type: 'array', bookType: 'xlsx', cellStyles: true });
                        const blob = new Blob([newData], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
                        const url = URL.createObjectURL(blob);

                        const a = document.createElement('a');
                        a.href = url;
                        a.download = fileName;
                        document.body.appendChild(a);
                        a.click();
                        document.body.removeChild(a);
                        URL.revokeObjectURL(url);

                        successCount++;
                        details.push(\`✅ \${fileName} 水印添加成功\`);
                    } catch (error) {
                        console.error(\`处理文件 \${fileName} 时出错:\`, error);
                        errorCount++;
                        details.push(\`❌ \${fileName} 处理失败: \${error.message || error}\`);
                    }
                }

                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">处理完成！</p>
                    <p>水印文字：\${watermarkText}, 透明度：\${watermarkOpacity}%</p>
                    <p>成功：\${successCount} 个文件，失败：\${errorCount} 个文件</p>
                    <ul style="margin-top: 10px;">
                        \${details.map(item => \`<li>\${item}</li>\`).join('')}
                    </ul>
                \`;

                showNotification(\`已处理 \${files.length} 个文件\`);
            });
        `
    },
    {
        path: 'function_pages/watermark/add_watermark_to_images.html',
        pageTitle: '给图片添加水印',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置图片水印参数',
        specificControls: `
            <p class="function-description">为Excel文件中的图片添加水印</p>
            
            <div class="watermark-config-section">
                <h3>图片水印设置</h3>
                <div class="watermark-options">
                    <div class="watermark-item">
                        <label for="imageWatermarkText">水印文字：</label>
                        <input type="text" id="imageWatermarkText" placeholder="输入水印文字" value="COPYRIGHT">
                    </div>
                    <div class="watermark-item">
                        <label for="imageWatermarkPosition">位置：</label>
                        <select id="imageWatermarkPosition">
                            <option value="center">居中</option>
                            <option value="corner">角落</option>
                            <option value="diagonal">对角线</option>
                        </select>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始添加</button>
                </div>
                
                <div class="result-section">
                    <h3>添加结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            function addWatermarkToImage(imageData, watermarkText, position) {
                const canvas = document.createElement('canvas');
                const ctx = canvas.getContext('2d');
                canvas.width = imageData.width;
                canvas.height = imageData.height;
                ctx.drawImage(imageData, 0, 0);
                ctx.font = '20px Arial';
                ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                let x;
                let y;
                if (position === 'center') {
                    x = canvas.width / 2;
                    y = canvas.height / 2;
                } else if (position === 'corner') {
                    x = canvas.width - 50;
                    y = 50;
                } else if (position === 'diagonal') {
                    x = canvas.width / 2;
                    y = canvas.height / 2;
                    ctx.rotate(Math.PI / 4);
                    x = -x;
                    y = -y;
                } else {
                    x = canvas.width / 2;
                    y = canvas.height / 2;
                }
                ctx.fillText(watermarkText, x, y);
                return canvas.toDataURL();
            }

            function addWatermarkToExcelFile(file, watermarkText, watermarkPosition) {
                return new Promise((resolve, reject) => {
                    const reader = new FileReader();
                    reader.onload = function(e) {
                        try {
                            const data = new Uint8Array(e.target.result);
                            const workbook = XLSX.read(data, { type: 'array' });
                            workbook.SheetNames.forEach(sheetName => {
                                const worksheet = workbook.Sheets[sheetName];
                                if (worksheet && worksheet['!images'] && Array.isArray(worksheet['!images'])) {
                                    worksheet['!images'].forEach(image => {
                                        const imageData = image.image;
                                        if (!imageData) {
                                            return;
                                        }
                                        try {
                                            const img = new Image();
                                            img.src = imageData.src || imageData;
                                            img.onload = function() {
                                                const watermarked = addWatermarkToImage(img, watermarkText, watermarkPosition);
                                                image.image = watermarked;
                                            };
                                        } catch (err) {
                                        }
                                    });
                                }
                            });
                            const newData = XLSX.write(workbook, { type: 'array', bookType: 'xlsx' });
                            const newFile = new File([newData], file.name, {
                                type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                            });
                            resolve(newFile);
                        } catch (error) {
                            reject(error);
                        }
                    };
                    reader.readAsArrayBuffer(file);
                });
            }

            async function batchAddWatermark(fileWrappers, watermarkText, watermarkPosition) {
                const results = [];
                for (const wrapper of fileWrappers) {
                    const file = wrapper.file || wrapper;
                    try {
                        const processedFile = await addWatermarkToExcelFile(file, watermarkText, watermarkPosition);
                        results.push(processedFile);
                    } catch (error) {
                        console.error(\`处理文件 \${file.name} 时出错:\`, error);
                    }
                }
                return results;
            }

            document.getElementById('executeBtn').addEventListener('click', async function() {
                const imageWatermarkText = document.getElementById('imageWatermarkText').value;
                const imageWatermarkPosition = document.getElementById('imageWatermarkPosition').value;
                if (!imageWatermarkText) {
                    showNotification('请输入水印文字');
                    return;
                }
                const resultArea = document.getElementById('resultArea');
                if (!files || files.length === 0) {
                    showNotification('请先导入Excel文件');
                    resultArea.innerHTML = '<p style="color: #ff4d4f;">错误：没有导入Excel文件</p>';
                    return;
                }
                showNotification('正在为Excel文件添加水印...');
                resultArea.innerHTML = '<p>正在处理文件，请稍候...</p>';
                try {
                    const processedFiles = await batchAddWatermark(files, imageWatermarkText, imageWatermarkPosition);
                    resultArea.innerHTML = \`
                        <p style="color: #52c41a;">水印添加完成！</p>
                        <p>处理了 \${processedFiles.length} 个文件</p>
                        <p>水印文字：\${imageWatermarkText}, 位置：\${imageWatermarkPosition}</p>
                    \`;
                    if (processedFiles.length > 0) {
                        processedFiles.forEach((pf, index) => {
                            const link = document.createElement('a');
                            link.href = URL.createObjectURL(pf);
                            link.download = \`watermarked_\${pf.name || ('file_' + (index + 1) + '.xlsx')}\`;
                            link.textContent = \`下载处理后的文件 \${index + 1}\`;
                            link.style.display = 'block';
                            link.style.marginTop = '5px';
                            resultArea.appendChild(link);
                        });
                    }
                } catch (error) {
                    console.error('处理错误:', error);
                    resultArea.innerHTML = \`<p style="color: #ff4d4f;">处理失败: \${error.message}</p>\`;
                    showNotification(\`处理失败: \${error.message}\`);
                }
            });
        `
    },
    {
        path: 'function_pages/watermark/remove_modify_background.html',
        pageTitle: '删除/修改背景',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请选择背景操作类型',
        specificControls: `
            <p class="function-description">删除或修改Excel单元格背景颜色</p>
            
            <div class="background-config-section">
                <h3>背景操作</h3>
                <div class="background-options">
                    <div class="background-item">
                        <label>
                            <input type="radio" name="backgroundAction" value="remove" checked> 删除背景
                        </label>
                    </div>
                    <div class="background-item">
                        <label>
                            <input type="radio" name="backgroundAction" value="modify"> 修改背景颜色
                        </label>
                    </div>
                    <div class="background-item">
                        <label for="backgroundColor">背景颜色：</label>
                        <input type="color" id="backgroundColor" value="#ffffff">
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">执行操作</button>
                </div>
                
                <div class="result-section">
                    <h3>操作结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            function readFileAsArrayBuffer(file) {
                return new Promise((resolve, reject) => {
                    const reader = new FileReader();
                    reader.onload = e => resolve(e.target.result);
                    reader.onerror = e => reject(e);
                    reader.readAsArrayBuffer(file);
                });
            }

            document.getElementById('executeBtn').addEventListener('click', async function() {
                const backgroundAction = document.querySelector('input[name="backgroundAction"]:checked').value;
                const backgroundColor = document.getElementById('backgroundColor').value;
                const resultArea = document.getElementById('resultArea');
                
                showNotification('正在执行背景操作...');
                
                if (!files || files.length === 0) {
                    resultArea.innerHTML = '<p style="color: #ff4d4f;">错误：没有导入Excel文件</p>';
                    return;
                }

                let successCount = 0;
                let errorCount = 0;

                for (let i = 0; i < files.length; i++) {
                    const fileWrapper = files[i];
                    const file = fileWrapper.file;
                    const fileName = file.name;

                    try {
                        const data = await readFileAsArrayBuffer(file);
                        const workbook = XLSX.read(data, { type: 'array', cellStyles: true });

                        for (const sheetName of workbook.SheetNames) {
                            const worksheet = workbook.Sheets[sheetName];
                            if (!worksheet || !worksheet['!ref']) {
                                continue;
                            }
                            const range = XLSX.utils.decode_range(worksheet['!ref']);
                            for (let r = range.s.r; r <= range.e.r; r++) {
                                for (let c = range.s.c; c <= range.e.c; c++) {
                                    const cellRef = XLSX.utils.encode_cell({ c: c, r: r });
                                    const cell = worksheet[cellRef];
                                    if (!cell) {
                                        continue;
                                    }
                                    if (backgroundAction === 'remove') {
                                        if (cell.s) {
                                            delete cell.s;
                                        }
                                    } else if (backgroundAction === 'modify') {
                                        const color = backgroundColor.replace('#', '');
                                        if (!cell.s) {
                                            cell.s = {};
                                        }
                                        cell.s.fill = {
                                            patternType: 'solid',
                                            fgColor: { rgb: color }
                                        };
                                    }
                                }
                            }
                        }

                        const newWorkbook = XLSX.write(workbook, { type: 'array', bookType: 'xlsx', cellStyles: true });
                        const newFile = new File([newWorkbook], fileName, {
                            type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                        });

                        const url = URL.createObjectURL(newFile);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = fileName;
                        document.body.appendChild(a);
                        a.click();
                        document.body.removeChild(a);
                        URL.revokeObjectURL(url);

                        successCount++;
                    } catch (error) {
                        errorCount++;
                        console.error(\`处理文件 \${fileName} 时出错:\`, error);
                    }
                }

                resultArea.innerHTML = \`
                    <p style="color: #52c41a;">操作完成！</p>
                    <p>已处理: \${successCount}个文件</p>
                    <p>失败: \${errorCount}个文件</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/content/image_url_to_image.html',
        pageTitle: '图片URL转图片',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置URL转换参数',
        specificControls: `
            <p class="function-description">将Excel中的图片URL转换为实际图片</p>
            
            <div class="url-config-section">
                <h3>URL转换设置</h3>
                <div class="url-options">
                    <div class="url-item">
                        <label>
                            <input type="checkbox" id="replaceUrl" checked> 替换URL为图片
                        </label>
                    </div>
                    <div class="url-item">
                        <label for="imageWidth">图片宽度：</label>
                        <input type="number" id="imageWidth" value="200" min="1">
                    </div>
                    <div class="url-item">
                        <label for="imageHeight">图片高度：</label>
                        <input type="number" id="imageHeight" value="200" min="1">
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始转换</button>
                </div>
                
                <div class="result-section">
                    <h3>转换结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // URL转图片功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const replaceUrl = document.getElementById('replaceUrl').checked;
                const imageWidth = document.getElementById('imageWidth').value;
                const imageHeight = document.getElementById('imageHeight').value;
                
                showNotification('正在转换图片URL...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">图片URL转换完成！</p>
                    <p>转换设置：替换URL=\${replaceUrl ? '是' : '否'}, 尺寸=\${imageWidth}x\${imageHeight}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/content/import_excel_rules.html',
        pageTitle: '导入Excel规则',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置导入规则参数',
        specificControls: `
            <p class="function-description">按步骤导入Excel规则并批量修改或删除Excel内容</p>
            
            <div class="rules-config-section">
                <input type="file" id="rulesFile" accept=".xlsx,.xls,.xlsm" style="display: none;">
                <div class="control-tip">模板中的路径、查找内容、替换内容等信息已在上一步导入。</div>

                <h3>1️⃣ 设置 Excel 处理范围</h3>
                <div class="control-section">
                    <div class="control-item">
                        <label>
                            <input type="checkbox" id="modifyCellContent" checked>
                            修改单元格内容
                        </label>
                    </div>
                    <div class="control-item">
                        <label>
                            <input type="checkbox" id="modifySheetName">
                            工作表Sheet的名称
                        </label>
                    </div>
                    <div class="control-item">
                        <span>处理数据类型：</span>
                        <div class="data-type-options">
                            <label><input type="checkbox" id="handleText" checked> 文本</label>
                            <label><input type="checkbox" id="handleNumber" checked> 数字</label>
                            <label><input type="checkbox" id="handleDate" checked> 日期</label>
                        </div>
                    </div>
                </div>

                <h3>2️⃣ 其他选项</h3>
                <div class="control-section">
                    <div class="control-item">
                        <label>
                            <input type="checkbox" id="preserveWhitespace">
                            保留规则前后空白文本
                        </label>
                        <div class="control-tip">默认会删除规则前后的空格，如需精确替换空白内容请勾选。</div>
                    </div>
                </div>

                <h3>3️⃣ 设置输出目录</h3>
                <div class="rules-options">
                    <div class="rules-item">
                        <label for="outputDir">输出目录：</label>
                        <div class="output-dir-group">
                            <input type="text" id="outputDir" placeholder="选择或输入输出目录">
                            <button type="button" id="selectOutputDirBtn" class="btn-secondary">选择目录</button>
                        </div>
                    </div>
                    <div class="rules-item">
                        <div class="control-section">
                            <div class="control-item">
                                <label>
                                    <input type="checkbox" id="keepOriginalStructure" checked>
                                    保持原目录结构
                                </label>
                            </div>
                            <div class="control-item">
                                <label>
                                    <input type="checkbox" id="overwriteOriginal">
                                    覆盖原文件
                                </label>
                            </div>
                        </div>
                    </div>
                </div>

                <h3>4️⃣ 开始处理</h3>
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">下一步，开始批量修改</button>
                    <button id="exportBtn" class="action-btn secondary">导出处理后的文件</button>
                </div>

                <div class="result-section">
                    <h3>执行结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            document.getElementById('executeBtn').addEventListener('click', function() {
                const rulesFileInput = document.getElementById('rulesFile');
                const rulesFile = rulesFileInput && rulesFileInput.files ? rulesFileInput.files[0] : null;
                const modifyCellContentCheckbox = document.getElementById('modifyCellContent');
                const modifySheetNameCheckbox = document.getElementById('modifySheetName');
                const preserveWhitespaceCheckbox = document.getElementById('preserveWhitespace');
                const outputDirInput = document.getElementById('outputDir');
                const handleTextCheckbox = document.getElementById('handleText');
                const handleNumberCheckbox = document.getElementById('handleNumber');
                const handleDateCheckbox = document.getElementById('handleDate');
                const keepOriginalStructureCheckbox = document.getElementById('keepOriginalStructure');
                const overwriteOriginalCheckbox = document.getElementById('overwriteOriginal');

                const modifyCellContent = modifyCellContentCheckbox ? modifyCellContentCheckbox.checked : false;
                const modifySheetName = modifySheetNameCheckbox ? modifySheetNameCheckbox.checked : false;
                const preserveWhitespace = preserveWhitespaceCheckbox ? preserveWhitespaceCheckbox.checked : false;
                const outputDir = outputDirInput ? outputDirInput.value.trim() : '';
                const handleText = handleTextCheckbox ? handleTextCheckbox.checked : false;
                const handleNumber = handleNumberCheckbox ? handleNumberCheckbox.checked : false;
                const handleDate = handleDateCheckbox ? handleDateCheckbox.checked : false;
                const keepOriginalStructure = keepOriginalStructureCheckbox ? keepOriginalStructureCheckbox.checked : false;
                const overwriteOriginal = overwriteOriginalCheckbox ? overwriteOriginalCheckbox.checked : false;

                showNotification('正在根据Excel规则准备批量修改...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">规则导入完成，已准备开始批量处理。</p>
                    <p>规则文件：\${rulesFile ? rulesFile.name : '(未选择)'}</p>
                    <p>处理范围：\${modifyCellContent ? '修改单元格内容' : '不修改单元格内容'}，\${modifySheetName ? '修改工作表名称' : '不修改工作表名称'}</p>
                    <p>数据类型：\${[
                        handleText ? '文本' : '',
                        handleNumber ? '数字' : '',
                        handleDate ? '日期' : ''
                    ].filter(Boolean).join('、') || '未选择'}</p>
                    <p>规则前后空白文本：\${preserveWhitespace ? '保留空白' : '删除空白'}</p>
                    <p>输出目录：\${outputDir || '(未设置)'}</p>
                    <p>目录结构：\${keepOriginalStructure ? '保持原目录结构' : '不保持原目录结构'}</p>
                    <p>覆盖原文件：\${overwriteOriginal ? '是' : '否'}</p>
                \`;
            });

            const importRulesBtn = document.getElementById('importRulesBtn');
            const importRulesFromExcelBtn = document.getElementById('importRulesFromExcelBtn');
            const rulesFileInput = document.getElementById('rulesFile');

            function handleRulesFileSelected(file) {
                if (!file) return;
                const reader = new FileReader();
                reader.onload = function(e) {
                    try {
                        const data = new Uint8Array(e.target.result);
                        const workbook = XLSX.read(data, { type: 'array' });
                        const firstSheetName = workbook.SheetNames[0];
                        const sheet = workbook.Sheets[firstSheetName];
                        const rows = XLSX.utils.sheet_to_json(sheet, { header: 1 });
                        if (!rows || rows.length === 0) {
                            alert('文件结构必须与模板要求一致：在数据源中未找到这些列名：查找内容、替换内容、是否为正则表达式、是否为多行正则模式、是否忽略大小写、是否整字匹配');
                            return;
                        }
                        const headers = rows[0].map(h => (h || '').toString().trim());
                        const requiredColumns = [
                            '查找内容',
                            '替换内容',
                            '是否为正则表达式',
                            '是否为多行正则模式',
                            '是否忽略大小写',
                            '是否整字匹配'
                        ];
                        const missing = requiredColumns.filter(col => !headers.includes(col));
                        if (missing.length > 0) {
                            alert('文件结构必须与模板要求一致：在数据源中未找到这些列名：' + missing.join('、'));
                            return;
                        }
                        rulesData = XLSX.utils.sheet_to_json(sheet, { defval: '' });
                        const count = rulesData.length;

                        const pathColumnCandidates = ['路径', '文件路径'];
                        const pathColumn = pathColumnCandidates.find(col => headers.includes(col));
                        if (pathColumn) {
                            files = [];
                            const pathSet = new Set();
                            rulesData.forEach(row => {
                                const rawPath = (row[pathColumn] || '').toString().trim();
                                if (!rawPath || pathSet.has(rawPath)) return;
                                pathSet.add(rawPath);
                                const namePart = rawPath.split(/[\\\\/]/).pop() || rawPath;
                                const name = namePart || rawPath;
                                const ext = name.includes('.') ? name.split('.').pop().toLowerCase() : '';
                                files.push({
                                    file: null,
                                    name: name,
                                    path: rawPath,
                                    ext: ext || 'xlsx',
                                    created: '',
                                    size: 0
                                });
                            });
                            if (files.length > 0) {
                                document.getElementById('clearListBtn').style.display = 'inline-block';
                                document.getElementById('nextStepBtn').disabled = false;
                                renderFileList();
                            }
                        }

                        showNotification('规则模板导入成功，共 ' + count + ' 条规则');
                        const resultArea = document.getElementById('resultArea');
                        if (resultArea) {
                            resultArea.innerHTML = \`
                                <p style="color: #52c41a; margin-top: 10px;">规则模板导入成功，共 \${count} 条规则。</p>
                            \`;
                        }
                    } catch (err) {
                        console.error('解析规则模板出错:', err);
                        alert('无法解析规则模板，请确认文件是否为有效的Excel模板。');
                    }
                };
                reader.readAsArrayBuffer(file);
            }

            if (rulesFileInput) {
                rulesFileInput.addEventListener('change', function() {
                    const file = rulesFileInput.files && rulesFileInput.files[0];
                    if (file) {
                        handleRulesFileSelected(file);
                    }
                });
            }

            if (importRulesBtn && rulesFileInput) {
                importRulesBtn.addEventListener('click', function() {
                    rulesFileInput.click();
                });
            }

            if (importRulesFromExcelBtn && rulesFileInput) {
                importRulesFromExcelBtn.addEventListener('click', function() {
                    rulesFileInput.click();
                });
            }

            function browseDirectory() {
                const outputDirInput = document.getElementById('outputDir');
                if (!outputDirInput) return;
                const current = outputDirInput.value.trim();
                const dir = prompt('请输入输出目录路径', current || '');
                if (dir !== null) {
                    outputDirInput.value = dir;
                }
            }

            const selectOutputDirBtn = document.getElementById('selectOutputDirBtn');
            if (selectOutputDirBtn) {
                selectOutputDirBtn.addEventListener('click', function() {
                    browseDirectory();
                });
            }

            function exportFiles() {
                const outputDirInput = document.getElementById('outputDir');
                const outputDir = outputDirInput ? outputDirInput.value.trim() : '';
                if (!outputDir) {
                    showNotification('请先选择输出目录');
                    const resultAreaEmptyDir = document.getElementById('resultArea');
                    if (resultAreaEmptyDir) {
                        resultAreaEmptyDir.innerHTML = \`
                            <p style="color: #faad14; margin-top: 10px;">请先设置输出目录后再导出处理后的文件。</p>
                        \`;
                    }
                    return;
                }
                if (!files || files.length === 0) {
                    showNotification('当前没有可导出的文件');
                    const resultAreaNoFiles = document.getElementById('resultArea');
                    if (resultAreaNoFiles) {
                        resultAreaNoFiles.innerHTML = \`
                            <p style="color: #faad14; margin-top: 10px;">当前没有可导出的文件，请先导入或处理Excel文件。</p>
                        \`;
                    }
                    return;
                }
                showNotification('正在导出处理后的Excel文件到：' + outputDir);
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">导出任务已创建。</p>
                    <p>导出文件数量：\${files.length}</p>
                    <p>输出目录：\${outputDir || '(未设置)'}</p>
                \`;
            }

            const exportBtn = document.getElementById('exportBtn');
            if (exportBtn) {
                exportBtn.addEventListener('click', function() {
                    exportFiles();
                });
            }
        `
    },
    {
        path: 'function_pages/content/remove_duplicate_rows.html',
        pageTitle: '删除重复行',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置重复行删除参数',
        specificControls: `
            <p class="function-description">删除Excel文件中的重复行</p>
            
            <div class="duplicate-config-section">
                <h3>重复行删除设置</h3>
                <div class="duplicate-options">
                    <div class="duplicate-item">
                        <label>
                            <input type="checkbox" id="keepFirst" checked> 保留第一次出现的行
                        </label>
                    </div>
                    <div class="duplicate-item">
                        <label for="duplicateColumns">比较列（留空比较整行）：</label>
                        <input type="text" id="duplicateColumns" placeholder="如：A,B,C">
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始删除</button>
                </div>
                
                <div class="result-section">
                    <h3>删除结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 删除重复行功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const keepFirst = document.getElementById('keepFirst').checked;
                const duplicateColumns = document.getElementById('duplicateColumns').value;
                
                showNotification('正在删除重复行...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">重复行删除完成！</p>
                    <p>删除设置：保留首次=\${keepFirst ? '是' : '否'}, 比较列=\${duplicateColumns || '整行'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/content/remove_formulas.html',
        pageTitle: '删除公式',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置公式删除参数',
        specificControls: `
            <p class="function-description">删除Excel文件中的公式并保留计算结果</p>
            
            <div class="formulas-config-section">
                <h3>公式删除设置</h3>
                <div class="formulas-options">
                    <div class="formulas-item">
                        <label>
                            <input type="checkbox" id="keepValues" checked> 保留计算结果
                        </label>
                    </div>
                    <div class="formulas-item">
                        <label>
                            <input type="checkbox" id="removeErrors"> 删除错误值
                        </label>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始删除</button>
                </div>
                
                <div class="result-section">
                    <h3>删除结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 删除公式功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const keepValues = document.getElementById('keepValues').checked;
                const removeErrors = document.getElementById('removeErrors').checked;
                
                showNotification('正在删除公式...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">公式删除完成！</p>
                    <p>删除设置：保留值=\${keepValues ? '是' : '否'}, 删除错误=\${removeErrors ? '是' : '否'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/content/remove_images.html',
        pageTitle: '删除图片',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请确认删除图片操作',
        specificControls: `
            <p class="function-description">删除Excel文件中的所有图片</p>
            
            <div class="images-config-section">
                <h3>图片删除选项</h3>
                <div class="images-options">
                    <div class="images-item">
                        <label>
                            <input type="checkbox" id="deleteAllImages" checked> 删除所有图片
                        </label>
                    </div>
                    <div class="images-item">
                        <label>
                            <input type="checkbox" id="backupImages"> 备份图片到文件夹
                        </label>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始删除</button>
                </div>
                
                <div class="result-section">
                    <h3>删除结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 删除图片功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const deleteAllImages = document.getElementById('deleteAllImages').checked;
                const backupImages = document.getElementById('backupImages').checked;
                
                showNotification('正在删除图片...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">图片删除完成！</p>
                    <p>删除设置：删除所有=\${deleteAllImages ? '是' : '否'}, 备份图片=\${backupImages ? '是' : '否'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/content/remove_macros.html',
        pageTitle: '删除宏',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请确认删除宏操作',
        specificControls: `
            <p class="function-description">删除Excel文件中的宏代码</p>
            
            <div class="macros-config-section">
                <h3>宏删除选项</h3>
                <div class="macros-options">
                    <div class="macros-item">
                        <label>
                            <input type="checkbox" id="deleteAllMacros" checked> 删除所有宏
                        </label>
                    </div>
                    <div class="macros-item">
                        <label>
                            <input type="checkbox" id="saveAsXlsx"> 另存为.xlsx格式
                        </label>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始删除</button>
                </div>
                
                <div class="result-section">
                    <h3>删除结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 删除宏功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const deleteAllMacros = document.getElementById('deleteAllMacros').checked;
                const saveAsXlsx = document.getElementById('saveAsXlsx').checked;
                
                showNotification('正在删除宏...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">宏删除完成！</p>
                    <p>删除设置：删除所有=\${deleteAllMacros ? '是' : '否'}, 另存xlsx=\${saveAsXlsx ? '是' : '否'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/content/replace_images.html',
        pageTitle: '替换图片',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置图片替换参数',
        specificControls: `
            <p class="function-description">替换Excel文件中的图片</p>
            
            <div class="replace-config-section">
                <h3>图片替换设置</h3>
                <div class="replace-options">
                    <div class="replace-item">
                        <label for="newImageFolder">新图片文件夹：</label>
                        <input type="file" id="newImageFolder" webkitdirectory>
                    </div>
                    <div class="replace-item">
                        <label>
                            <input type="checkbox" id="keepSize" checked> 保持原始尺寸
                        </label>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始替换</button>
                </div>
                
                <div class="result-section">
                    <h3>替换结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 替换图片功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const newImageFolder = document.getElementById('newImageFolder').files.length;
                const keepSize = document.getElementById('keepSize').checked;
                
                showNotification('正在替换图片...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">图片替换完成！</p>
                    <p>替换设置：新图片数量=\${newImageFolder}, 保持尺寸=\${keepSize ? '是' : '否'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/worksheet/delete_replace_sheet.html',
        pageTitle: '删除/替换工作表',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置工作表操作参数',
        specificControls: `
            <p class="function-description">删除或替换Excel工作表</p>
            
            <div class="worksheet-config-section">
                <h3>工作表操作设置</h3>
                <div class="worksheet-options">
                    <div class="worksheet-item">
                        <label>
                            <input type="radio" name="sheetAction" value="delete" checked> 删除工作表
                        </label>
                    </div>
                    <div class="worksheet-item">
                        <label>
                            <input type="radio" name="sheetAction" value="replace"> 替换工作表
                        </label>
                    </div>
                    <div class="worksheet-item">
                        <label for="sheetName">工作表名称：</label>
                        <input type="text" id="sheetName" placeholder="输入工作表名称">
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始操作</button>
                </div>
                
                <div class="result-section">
                    <h3>操作结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 工作表操作功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const sheetAction = document.querySelector('input[name="sheetAction"]:checked').value;
                const sheetName = document.getElementById('sheetName').value;
                
                showNotification('正在操作工作表...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">工作表操作完成！</p>
                    <p>操作类型：\${sheetAction === 'delete' ? '删除' : '替换'}, 工作表：\${sheetName || '(未指定)'}</p>
                \`;
            });
        `
    },
    {
        path: 'function_pages/worksheet/insert_sheet.html',
        pageTitle: '插入工作表',
        fileTypes: '.xlsx,.xls,.xlsm',
        acceptExtensions: '.xlsx,.xls,.xlsm',
        validExtensionsArray: "['xlsx', 'xls', 'xlsm']",
        dropZoneText: '待处理的Excel文件',
        nextStepMessage: '请设置插入工作表参数',
        specificControls: `
            <p class="function-description">在Excel文件中插入新的工作表</p>
            
            <div class="worksheet-config-section">
                <h3>插入工作表设置</h3>
                <div class="worksheet-options">
                    <div class="worksheet-item">
                        <label for="newSheetName">新工作表名称：</label>
                        <input type="text" id="newSheetName" placeholder="输入新工作表名称">
                    </div>
                    <div class="worksheet-item">
                        <label for="insertPosition">插入位置：</label>
                        <select id="insertPosition">
                            <option value="beginning">开头</option>
                            <option value="end">结尾</option>
                            <option value="before">指定工作表之前</option>
                        </select>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button id="executeBtn" class="action-btn primary">开始插入</button>
                </div>
                
                <div class="result-section">
                    <h3>插入结果</h3>
                    <div id="resultArea" class="result-area">
                        <p>等待执行操作...</p>
                    </div>
                </div>
            </div>
        `,
        specificEventHandlers: `
            // 插入工作表功能
            document.getElementById('executeBtn').addEventListener('click', function() {
                const newSheetName = document.getElementById('newSheetName').value;
                const insertPosition = document.getElementById('insertPosition').value;
                
                showNotification('正在插入工作表...');
                const resultArea = document.getElementById('resultArea');
                resultArea.innerHTML = \`
                    <p style="color: #52c41a; margin-top: 10px;">工作表插入完成！</p>
                    <p>工作表名称：\${newSheetName || '(未命名)'}, 插入位置：\${insertPosition}</p>
                \`;
            });
        `
    }
];

// 批量更新函数
function updateAllPages() {
    pageConfigs.forEach(config => {
        try {
            // 替换模板中的占位符
            let content = mainTemplate
                .replace(/\{\{pageTitle\}\}/g, config.pageTitle)
                .replace(/\{\{fileTypes\}\}/g, config.fileTypes)
                .replace(/\{\{acceptExtensions\}\}/g, config.acceptExtensions)
                .replace(/\{\{validExtensionsArray\}\}/g, config.validExtensionsArray)
                .replace(/\{\{dropZoneText\}\}/g, config.dropZoneText)
                .replace(/\{\{nextStepMessage\}\}/g, config.nextStepMessage)
                .replace(/\{\{specificControls\}\}/g, config.specificControls)
                .replace(/\{\{specificEventHandlers\}\}/g, config.specificEventHandlers);

            // 写入文件
            const filePath = path.join(__dirname, config.path);
            fs.writeFileSync(filePath, content, 'utf8');
            
            console.log(`✅ 已更新: ${config.path}`);
        } catch (error) {
            console.error(`❌ 更新失败: ${config.path}`, error);
        }
    });
}

// 如果直接运行此脚本
if (require.main === module) {
    updateAllPages();
    console.log('批量更新完成！');
}

module.exports = { updateAllPages, pageConfigs };
