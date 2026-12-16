(function (host, factory) {
    const api = factory();
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
    if (host) host.Math2HandwritingDrafts = api;
})(typeof window === 'undefined' ? null : window, function () {
    'use strict';
    const prefix = 'mathb:math2-ink:v1:';
    const maxEntries = 8;
    const maxLength = 420000;
    const validKey = key => typeof key === 'string' && /^[a-f0-9]{64}$/.test(key);
    const validPng = value => typeof value === 'string' && value.length <= maxLength
        && /^data:image\/png;base64,[A-Za-z0-9+/]+=*$/.test(value);

    function read(storage, key) {
        if (!validKey(key)) return null;
        try {
            const value = storage.getItem(prefix + key);
            return validPng(value) ? value : null;
        } catch (_) { return null; }
    }

    function save(storage, key, value) {
        if (!validKey(key) || (value !== null && !validPng(value))) return false;
        const slot = prefix + key;
        try {
            storage.removeItem(slot);
            if (value === null) return true;
            const drafts = Array.from({ length: storage.length }, (_, i) => storage.key(i))
                .filter(entry => entry?.startsWith(prefix));
            while (drafts.length >= maxEntries) storage.removeItem(drafts.shift());
            storage.setItem(slot, value);
            return true;
        } catch (_) { return false; }
    }

    function fillRecognizedFields(fields, answer, emit) {
        if (!answer || typeof answer !== 'object' || Array.isArray(answer) || fields.length < 2) return false;
        const resolved = fields.map(([key, control]) => [control,
            Object.prototype.hasOwnProperty.call(answer, key) && ['string', 'number'].includes(typeof answer[key])
                ? String(answer[key]).trim() : '']);
        if (resolved.some(([control, value]) => !control || control.disabled || control.readOnly
            || !value || (control.value && control.value !== value
                && control.dataset.math2AiFilled !== control.value))) return false;
        resolved.forEach(([control, value]) => {
            control.value = value;
            emit(control);
            control.dataset.math2AiFilled = control.value;
        });
        return true;
    }

    return { read, save, fillRecognizedFields };
});
