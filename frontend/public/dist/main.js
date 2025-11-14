// Main entry point for the TypeScript Option Chain application
import { OptionChainApp } from './components/OptionChainApp';
/**
 * Initialize the application when DOM is ready
 */
function initializeApp() {
    try {
        const app = new OptionChainApp();
        // Initialize the application
        app.initialize().catch(error => {
            console.error('Failed to initialize application:', error);
            alert('Failed to initialize application. Please check console for details.');
        });
        // Make app available globally for debugging
        window.optionChainApp = app;
        console.log('Option Chain TypeScript application initialized successfully');
    }
    catch (error) {
        console.error('Failed to create OptionChainApp:', error);
        alert('Failed to initialize application. Please check console for details.');
    }
}
/**
 * Check if DOM is ready and initialize the app
 */
function checkDOMReady() {
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initializeApp);
    }
    else {
        initializeApp();
    }
}
// Start the application
checkDOMReady();
//# sourceMappingURL=main.js.map