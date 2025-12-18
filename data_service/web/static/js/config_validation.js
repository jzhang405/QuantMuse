/**
 * 配置验证模块 - QuantMuse中国市场适配
 * 主要功能：验证系统配置的合规性，检测境外接口，提供修复建议
 */

class ConfigValidator {
    constructor() {
        this.rules = {
            // 禁止的境外交易所
            forbiddenExchanges: ['binance', 'okx', 'coinbase', 'kraken', 'bitfinex'],
            // 禁止的境外数据源
            forbiddenDataSources: ['alpha_vantage', 'yahoo_finance', 'quandl', 'iex'],
            // 禁止的境外AI模型
            forbiddenAIModels: ['openai', 'anthropic', 'cohere', 'huggingface'],
            // 推荐的国内数据源
            recommendedDataSources: ['tushare', 'eastmoney', 'sina'],
            // 推荐的国内AI模型
            recommendedAIModels: ['deepseek', 'minimax', 'zhipuai', 'qwen']
        };

        this.init();
    }

    /**
     * 初始化验证器
     */
    init() {
        this.bindEvents();
        this.validateOnLoad();
    }

    /**
     * 绑定事件监听器
     */
    bindEvents() {
        // 配置表单提交时验证
        $(document).on('submit', 'form.config-form', (e) => {
            if (!this.validateForm(e.target)) {
                e.preventDefault();
                this.showValidationErrors();
            }
        });

        // 配置项变化时实时验证
        $(document).on('change', '.config-input', (e) => {
            this.validateField(e.target);
        });

        // 境外接口切换时警告
        $(document).on('change', '.foreign-interface-toggle', (e) => {
            if (e.target.checked) {
                this.showForeignInterfaceWarning();
            }
        });
    }

    /**
     * 页面加载时验证
     */
    validateOnLoad() {
        // 检查当前配置的合规性
        this.checkCurrentConfig();
    }

    /**
     * 验证整个配置表单
     * @param {HTMLFormElement} form - 表单元素
     * @returns {boolean} - 验证是否通过
     */
    validateForm(form) {
        const formData = new FormData(form);
        const config = Object.fromEntries(formData.entries());

        this.clearValidationErrors();

        let isValid = true;
        const errors = [];

        // 检查境外交易所
        if (this.hasForbiddenExchanges(config)) {
            isValid = false;
            errors.push({
                field: 'exchange',
                message: '检测到禁用的境外交易所，请使用国内合规券商'
            });
        }

        // 检查境外数据源
        if (this.hasForbiddenDataSources(config)) {
            isValid = false;
            errors.push({
                field: 'data_source',
                message: '检测到禁用的境外数据源，建议使用Tushare等国内数据源'
            });
        }

        // 检查境外AI模型
        if (this.hasForbiddenAIModels(config)) {
            isValid = false;
            errors.push({
                field: 'ai_model',
                message: '检测到禁用的境外AI模型，建议使用DeepSeek或MiniMax等国内模型'
            });
        }

        // 检查API密钥配置
        if (!this.hasRequiredAPIKeys(config)) {
            isValid = false;
            errors.push({
                field: 'api_keys',
                message: '缺少必需的API密钥配置'
            });
        }

        // 检查数据存储位置
        if (!this.hasDomesticDataStorage(config)) {
            isValid = false;
            errors.push({
                field: 'data_storage',
                message: '数据存储位置不符合合规要求'
            });
        }

        this.validationErrors = errors;
        return isValid;
    }

    /**
     * 验证单个字段
     * @param {HTMLElement} field - 输入字段
     */
    validateField(field) {
        const fieldName = field.name;
        const fieldValue = field.value;

        // 根据字段名进行特定验证
        switch (fieldName) {
            case 'exchange':
                this.validateExchangeField(field);
                break;
            case 'data_source':
                this.validateDataSourceField(field);
                break;
            case 'ai_model':
                this.validateAIModelField(field);
                break;
            case 'api_key_tushare':
            case 'api_key_deepseek':
            case 'api_key_minimax':
                this.validateAPIKeyField(field);
                break;
        }
    }

    /**
     * 验证交易所字段
     */
    validateExchangeField(field) {
        const value = field.value.toLowerCase();

        if (this.rules.forbiddenExchanges.includes(value)) {
            this.showFieldError(field, '该交易所不符合中国合规要求');
            field.classList.add('is-invalid');
        } else {
            this.clearFieldError(field);
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    }

    /**
     * 验证数据源字段
     */
    validateDataSourceField(field) {
        const value = field.value.toLowerCase();

        if (this.rules.forbiddenDataSources.includes(value)) {
            this.showFieldError(field, '建议使用Tushare等国内合规数据源');
            field.classList.add('is-invalid');
        } else {
            this.clearFieldError(field);
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    }

    /**
     * 验证AI模型字段
     */
    validateAIModelField(field) {
        const value = field.value.toLowerCase();

        if (this.rules.forbiddenAIModels.includes(value)) {
            this.showFieldError(field, '建议使用DeepSeek或MiniMax等国内AI模型');
            field.classList.add('is-invalid');
        } else {
            this.clearFieldError(field);
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    }

    /**
     * 验证API密钥字段
     */
    validateAPIKeyField(field) {
        if (field.value && field.value.length < 10) {
            this.showFieldError(field, 'API密钥格式不正确');
            field.classList.add('is-invalid');
        } else if (field.value) {
            this.clearFieldError(field);
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    }

    /**
     * 检查当前配置的合规性
     */
    checkCurrentConfig() {
        $.get('/api/get-current-config', (config) => {
            const complianceScore = this.calculateComplianceScore(config);
            this.updateComplianceUI(complianceScore, config);
        });
    }

    /**
     * 计算合规评分
     * @param {Object} config - 配置对象
     * @returns {number} - 合规评分 (0-100)
     */
    calculateComplianceScore(config) {
        let score = 100;

        // 扣分项
        if (this.hasForbiddenExchanges(config)) score -= 30;
        if (this.hasForbiddenDataSources(config)) score -= 25;
        if (this.hasForbiddenAIModels(config)) score -= 20;
        if (!this.hasRequiredAPIKeys(config)) score -= 15;
        if (!this.hasDomesticDataStorage(config)) score -= 10;

        return Math.max(0, score);
    }

    /**
     * 更新合规性UI显示
     */
    updateComplianceUI(score, config) {
        const scoreElement = $('#complianceScore');
        const statusElement = $('#complianceStatus');

        if (scoreElement.length) {
            scoreElement.text(score + '%');

            // 根据评分设置颜色
            scoreElement.removeClass('text-success text-warning text-danger');
            if (score >= 90) {
                scoreElement.addClass('text-success');
            } else if (score >= 70) {
                scoreElement.addClass('text-warning');
            } else {
                scoreElement.addClass('text-danger');
            }
        }

        if (statusElement.length) {
            statusElement.text(this.getComplianceStatusText(score));
        }
    }

    /**
     * 获取合规状态文本
     */
    getComplianceStatusText(score) {
        if (score >= 90) return '合规';
        if (score >= 70) return '部分合规';
        return '不合规';
    }

    /**
     * 检查是否包含禁用的交易所
     */
    hasForbiddenExchanges(config) {
        return this.rules.forbiddenExchanges.some(exchange =>
            config.exchange && config.exchange.toLowerCase().includes(exchange)
        );
    }

    /**
     * 检查是否包含禁用的数据源
     */
    hasForbiddenDataSources(config) {
        return this.rules.forbiddenDataSources.some(source =>
            config.data_source && config.data_source.toLowerCase().includes(source)
        );
    }

    /**
     * 检查是否包含禁用的AI模型
     */
    hasForbiddenAIModels(config) {
        return this.rules.forbiddenAIModels.some(model =>
            config.ai_model && config.ai_model.toLowerCase().includes(model)
        );
    }

    /**
     * 检查是否有必需的API密钥
     */
    hasRequiredAPIKeys(config) {
        // 至少需要一个国内数据源的API密钥
        return config.api_key_tushare ||
               config.api_key_deepseek ||
               config.api_key_minimax;
    }

    /**
     * 检查是否使用国内数据存储
     */
    hasDomesticDataStorage(config) {
        // 简单的检查，实际实现可能需要更复杂的逻辑
        return !config.data_storage_region ||
               config.data_storage_region.toLowerCase() === 'china';
    }

    /**
     * 显示字段错误
     */
    showFieldError(field, message) {
        const feedbackId = field.id + '-feedback';
        let feedback = $('#' + feedbackId);

        if (!feedback.length) {
            feedback = $('<div>')
                .attr('id', feedbackId)
                .addClass('invalid-feedback')
                .insertAfter(field);
        }

        feedback.text(message);
    }

    /**
     * 清除字段错误
     */
    clearFieldError(field) {
        const feedbackId = field.id + '-feedback';
        $('#' + feedbackId).remove();
    }

    /**
     * 显示所有验证错误
     */
    showValidationErrors() {
        if (!this.validationErrors || !this.validationErrors.length) return;

        const errorHtml = this.validationErrors.map(error =>
            `<div class="alert alert-danger">
                <strong>${error.field}:</strong> ${error.message}
            </div>`
        ).join('');

        $('#validationErrors').html(errorHtml).show();
    }

    /**
     * 清除验证错误
     */
    clearValidationErrors() {
        $('#validationErrors').hide().html('');
        this.validationErrors = [];
    }

    /**
     * 显示境外接口警告
     */
    showForeignInterfaceWarning() {
        const confirmed = confirm(
            '警告：启用境外交易所可能违反中国金融监管规定。\n' +
            '请确保您已获得相应的许可并了解相关风险。\n\n' +
            '是否继续启用？'
        );

        if (!confirmed) {
            $('.foreign-interface-toggle').prop('checked', false);
        }
    }

    /**
     * 自动修复配置
     */
    autoFixConfig() {
        $.post('/api/auto-fix-compliance', (response) => {
            if (response.success) {
                alert('配置已自动修复为合规状态');
                window.location.reload();
            } else {
                alert('自动修复失败：' + response.message);
            }
        });
    }
}

// 页面加载完成后初始化验证器
$(document).ready(function() {
    window.configValidator = new ConfigValidator();
});

// 导出验证器类供其他模块使用
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ConfigValidator;
}