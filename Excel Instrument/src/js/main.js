// Excel工具箱主页面交互逻辑

// 文件选择和导入相关功能
function selectExcelFile() {
    // 创建文件输入元素
    const fileInput = document.createElement('input');
    fileInput.type = 'file';
    fileInput.accept = '.xlsx,.xls,.xlsm'; // Excel文件格式
    fileInput.multiple = true; // 允许多个文件选择
    
    fileInput.onchange = function(event) {
        const files = event.target.files;
        if (files.length > 0) {
            console.log('选择了文件:', Array.from(files).map(file => file.name));
            // 这里可以添加处理单个或多个Excel文件的逻辑
            handleExcelFiles(files);
        }
    };
    
    fileInput.click();
}

function selectExcelFolder() {
    // 创建文件输入元素，用于选择文件夹
    const folderInput = document.createElement('input');
    folderInput.type = 'file';
    folderInput.accept = '.xlsx,.xls,.xlsm'; // Excel文件格式
    folderInput.multiple = true; // 多个文件选择
    // 启用文件夹选择（Webkit浏览器）
    folderInput.webkitdirectory = true;
    // 对于非Webkit浏览器，提供一个属性替代
    folderInput.directory = true;
    folderInput.mozdirectory = true;
    
    folderInput.onchange = function(event) {
        const files = Array.from(event.target.files);
        if (files.length > 0) {
            console.log('选择了文件夹，包含', files.length, '个文件');
            // 这里可以添加处理多个Excel文件的逻辑
            handleExcelFiles(files);
        }
    };
    
    folderInput.click();
}

// 处理单个Excel文件的函数
function handleExcelFile(file) {
    // 这里可以添加具体的文件处理逻辑
    console.log('处理文件:', file.name);
    // 示例：显示文件信息
    alert(`已选择文件: ${file.name}\n大小: ${(file.size / 1024).toFixed(2)} KB\n类型: ${file.type}`);
}

// 处理多个Excel文件的函数
function handleExcelFiles(files) {
    // 这里可以添加处理多个文件的逻辑
    console.log('处理', files.length, '个文件');
    const fileNames = files.map(file => file.name).join('\n');
    alert(`已选择 ${files.length} 个Excel文件:\n${fileNames}`);
}

// 跳转到功能页面的函数
function goToMainPage(functionName, category) {
    // 根据功能名称确定跳转页面
    let pageUrl = '';
    switch(functionName) {
        case '按规则修改Excel内容':
            pageUrl = 'function_pages/content/modify_by_rules.html';
            break;
        case '导入Excel规则修改Excel内容':
            pageUrl = 'function_pages/content/import_excel_rules.html';
            break;
        case '根据模板生成Excel文档':
            pageUrl = 'function_pages/content/generate_from_template.html';
            break;
        case '替换Excel中的图片':
            pageUrl = 'function_pages/content/replace_images.html';
            break;
        case '删除Excel中的图片':
            pageUrl = 'function_pages/content/remove_images.html';
            break;
        case '删除Excel空白内容':
            pageUrl = 'function_pages/content/remove_blank_content.html';
            break;
        case '删除Excel公式':
            pageUrl = 'function_pages/content/remove_formulas.html';
            break;
        case '删除Excel重复行':
            pageUrl = 'function_pages/content/remove_duplicate_rows.html';
            break;
        case 'Excel中图片地址转为图片':
            pageUrl = 'function_pages/content/image_url_to_image.html';
            break;
        case '删除Excel中的宏':
            pageUrl = 'function_pages/content/remove_macros.html';
            break;
        case 'Excel转换为其它格式':
            pageUrl = 'function_pages/conversion/excel_to_other_formats.html';
            break;
        case 'Excel设置页眉页脚':
            pageUrl = 'function_pages/headerfooter/set_header_footer.html';
            break;
        case 'Excel删除页眉页脚':
            pageUrl = 'function_pages/headerfooter/remove_header_footer.html';
            break;
        case 'Excel添加水印':
            pageUrl = 'function_pages/watermark/add_watermark.html';
            break;
        case 'Excel中的图片添加水印':
            pageUrl = 'function_pages/watermark/add_watermark_to_images.html';
            break;
        case '删除或修改Excel背景图片':
            pageUrl = 'function_pages/watermark/remove_modify_background.html';
            break;
        case 'Excel拆分成多个文件':
            pageUrl = 'function_pages/merge/split_excel.html';
            break;
        case 'Excel合并成单个文件':
            pageUrl = 'function_pages/merge/merge_excel.html';
            break;
        case 'CSV拆分成多个文件':
            pageUrl = 'function_pages/merge/split_csv.html';
            break;
        case 'CSV合并成单个文件':
            pageUrl = 'function_pages/merge/merge_csv.html';
            break;
        case '删除或替换Excel的Sheet':
            pageUrl = 'function_pages/worksheet/delete_replace_sheet.html';
            break;
        case '在Excel的指定位置插入Sheet':
            pageUrl = 'function_pages/worksheet/insert_sheet.html';
            break;
        case '提取Excel文档中的图片':
            pageUrl = 'function_pages/extract/extract_images.html';
            break;
        case '提取Excel中的指定内容':
            pageUrl = 'function_pages/extract/extract_content.html';
            break;
        case '清空Excel文档元数据':
            pageUrl = 'function_pages/property/clear_metadata.html';
            break;
        case '修改Excel文档元数据':
            pageUrl = 'function_pages/property/modify_metadata.html';
            break;
        case '添加或删除Excel保护':
            pageUrl = 'function_pages/property/add_remove_protection.html';
            break;
        case 'Excel优化与压缩':
            pageUrl = 'function_pages/property/optimize_compress.html';
            break;
        default:
            // 对于未明确指定的功能，使用默认路径
            console.error(`未找到功能页面映射: ${functionName}`);
            pageUrl = `function_pages/${category}/${functionName.replace(/[\s\u4e00-\u9fa5]/g, '_').toLowerCase()}.html`;
    }
    
    // 跳转到功能页面
    window.location.href = pageUrl;
}

// 跳转到教程页面的函数
function goToTutorial(functionName, category) {
    // 跳转到教程页面
    window.location.href = `tutorial.html?function=${encodeURIComponent(functionName)}&category=${encodeURIComponent(category)}`;
}

document.addEventListener('DOMContentLoaded', function() {
    // 获取DOM元素
    const categoryItems = document.querySelectorAll('.category-item');
    const functionCards = document.querySelectorAll('.function-card');
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');
    const minimizeBtn = document.getElementById('minimizeBtn');
    const maximizeBtn = document.getElementById('maximizeBtn');
    const closeBtn = document.getElementById('closeBtn');
    const authBtn = document.getElementById('authBtn');
    const messageBtn = document.getElementById('messageBtn');
    const settingsBtn = document.getElementById('settingsBtn');

    // 分类导航点击事件
    categoryItems.forEach(item => {
        item.addEventListener('click', function() {
            // 移除所有活动状态
            categoryItems.forEach(i => i.classList.remove('active'));
            // 为当前点击项添加活动状态
            this.classList.add('active');
            
            const selectedCategory = this.getAttribute('data-category');
            // 如果选择的是"全部"，显示所有分类
            if (selectedCategory === 'all') {
                document.querySelectorAll('.category-section').forEach(section => {
                    section.classList.remove('hidden');
                });
            } else {
                // 否则，只显示选中的分类
                document.querySelectorAll('.category-section').forEach(section => {
                    section.classList.add('hidden');
                });
                document.querySelector(`.category-section[data-category="${selectedCategory}"]`)?.classList.remove('hidden');
            }
        });
    });

    // 搜索功能
    searchBtn.addEventListener('click', performSearch);
    searchInput.addEventListener('keyup', function(e) {
        if (e.key === 'Enter') {
            performSearch();
        }
    });

    // 过滤功能函数
    function filterFunctions(category) {
        functionCards.forEach(card => {
            const cardCategory = card.getAttribute('data-category');
            
            if (category === 'all' || cardCategory === category) {
                card.classList.remove('hidden');
            } else {
                card.classList.add('hidden');
            }
        });
    }

    // 执行搜索
    function performSearch() {
        const searchTerm = searchInput.value.toLowerCase().trim();
        
        if (!searchTerm) {
            // 如果搜索框为空，显示全部功能
            const activeCategory = document.querySelector('.category-item.active').getAttribute('data-category');
            filterFunctions(activeCategory);
            return;
        }

        // 隐藏所有卡片
        functionCards.forEach(card => {
            card.classList.add('hidden');
        });

        // 显示匹配的卡片
        functionCards.forEach(card => {
            const title = card.querySelector('h3').textContent.toLowerCase();
            const description = card.querySelector('p').textContent.toLowerCase();
            
            if (title.includes(searchTerm) || description.includes(searchTerm)) {
                card.classList.remove('hidden');
            }
        });
    }

    // 为所有操作按钮添加点击事件（除了教程按钮）
    const actionButtons = document.querySelectorAll('.action-btn:not(.tutorial-btn):not(.back-btn)');
    actionButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.stopPropagation(); // 阻止事件冒泡到父元素
            const functionCard = this.closest('.function-card');
            const functionName = functionCard.querySelector('h3').textContent;
            const category = functionCard.getAttribute('data-category');
            
            // 根据功能名称确定跳转页面
            let pageUrl = '';
            switch(functionName) {
                case '按规则修改Excel内容':
                    pageUrl = 'function_pages/content/modify_by_rules.html';
                    break;
                case '导入Excel规则修改Excel内容':
                    pageUrl = 'function_pages/content/import_excel_rules.html';
                    break;
                case '根据模板生成Excel文档':
                    pageUrl = 'function_pages/content/generate_from_template.html';
                    break;
                case '替换Excel中的图片':
                    pageUrl = 'function_pages/content/replace_images.html';
                    break;
                case '删除Excel中的图片':
                    pageUrl = 'function_pages/content/remove_images.html';
                    break;
                case '删除Excel空白内容':
                    pageUrl = 'function_pages/content/remove_blank_content.html';
                    break;
                case '删除Excel公式':
                    pageUrl = 'function_pages/content/remove_formulas.html';
                    break;
                case '删除Excel重复行':
                    pageUrl = 'function_pages/content/remove_duplicate_rows.html';
                    break;
                case 'Excel中图片地址转为图片':
                    pageUrl = 'function_pages/content/image_url_to_image.html';
                    break;
                case '删除Excel中的宏':
                    pageUrl = 'function_pages/content/remove_macros.html';
                    break;
                case 'Excel转换为其它格式':
                    pageUrl = 'function_pages/conversion/excel_to_other_formats.html';
                    break;
                case 'Excel设置页眉页脚':
                    pageUrl = 'function_pages/headerfooter/set_header_footer.html';
                    break;
                case 'Excel删除页眉页脚':
                    pageUrl = 'function_pages/headerfooter/remove_header_footer.html';
                    break;
                case 'Excel添加水印':
                    pageUrl = 'function_pages/watermark/add_watermark.html';
                    break;
                case 'Excel中的图片添加水印':
                    pageUrl = 'function_pages/watermark/add_watermark_to_images.html';
                    break;
                case '删除或修改Excel背景图片':
                    pageUrl = 'function_pages/watermark/remove_modify_background.html';
                    break;
                case 'Excel拆分成多个文件':
                    pageUrl = 'function_pages/merge/split_excel.html';
                    break;
                case 'Excel合并成单个文件':
                    pageUrl = 'function_pages/merge/merge_excel.html';
                    break;
                case 'CSV拆分成多个文件':
                    pageUrl = 'function_pages/merge/split_csv.html';
                    break;
                case 'CSV合并成单个文件':
                    pageUrl = 'function_pages/merge/merge_csv.html';
                    break;
                case '删除或替换Excel的Sheet':
                    pageUrl = 'function_pages/worksheet/delete_replace_sheet.html';
                    break;
                case '在Excel的指定位置插入Sheet':
                    pageUrl = 'function_pages/worksheet/insert_sheet.html';
                    break;
                case '提取Excel文档中的图片':
                    pageUrl = 'function_pages/extract/extract_images.html';
                    break;
                case '提取Excel中的指定内容':
                    pageUrl = 'function_pages/extract/extract_content.html';
                    break;
                case '清空Excel文档元数据':
                    pageUrl = 'function_pages/property/clear_metadata.html';
                    break;
                case '修改Excel文档元数据':
                    pageUrl = 'function_pages/property/modify_metadata.html';
                    break;
                case '添加或删除Excel保护':
                    pageUrl = 'function_pages/property/add_remove_protection.html';
                    break;
                case 'Excel优化与压缩':
                    pageUrl = 'function_pages/property/optimize_compress.html';
                    break;
                default:
                    // 对于未明确指定的功能，使用默认路径
                    console.error(`未找到功能页面映射: ${functionName}`);
                    pageUrl = `function_pages/${category}/${functionName.replace(/[\s\u4e00-\u9fa5]/g, '_').toLowerCase()}.html`;
            }
            
            // 跳转到功能页面
            window.location.href = pageUrl;
        });
    });
    
    // 窗口控制按钮事件
    if (minimizeBtn) {
        minimizeBtn.addEventListener('click', function() {
            alert('窗口最小化功能 - 在桌面应用中将窗口最小化');
        });
    }
    
    if (maximizeBtn) {
        maximizeBtn.addEventListener('click', function() {
            alert('窗口最大化/恢复功能 - 在桌面应用中切换窗口大小');
        });
    }
    
    if (closeBtn) {
        closeBtn.addEventListener('click', function() {
            if (confirm('确定要关闭Excel工具箱吗？')) {
                alert('窗口关闭功能 - 在桌面应用中关闭窗口');
            }
        });
    }
    
    // 登录/注册按钮事件
    if (authBtn) {
        authBtn.addEventListener('click', function() {
            alert('登录/注册功能');
        });
    }
    
    // 消息提示按钮事件
    if (messageBtn) {
        messageBtn.addEventListener('click', function() {
            alert('消息提示功能');
        });
    }
    
    // 设置按钮事件
    if (settingsBtn) {
        settingsBtn.addEventListener('click', function() {
            alert('设置功能');
        });
    }
});