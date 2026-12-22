frappe.ui.form.on('Ask Doubt Settings', {
	refresh(frm) {
		frm.add_custom_button(__('Rebuild Knowledge Index'), () => {
			frappe.confirm(__('Rebuild note chunks and embeddings from all enabled knowledge sources?'), () => {
				frappe.call({
					method: 'frontend_custom_app.api.doubts.rebuild_knowledge_index',
					freeze: true,
					freeze_message: __('Rebuilding knowledge index...'),
					callback(r) {
						const res = r.message || {};
						frappe.msgprint({
							title: __('Knowledge Index Rebuilt'),
							indicator: 'green',
							message: __('Sources: {0}<br>Chunks stored: {1}<br>Embeddings stored: {2}', [res.sources || 0, res.chunks || 0, res.embedded || 0])
						});
					}
				});
			});
		});

		frm.add_custom_button(__('Test Connection'), () => {
			frappe.call({
				method: 'frontend_custom_app.api.doubts.test_connection',
				args: {
					doc: {
						provider: frm.doc.provider,
						model: frm.doc.model,
						api_key: (frm.doc.api_key && !String(frm.doc.api_key).includes('*')) ? frm.doc.api_key : '',
						base_url: frm.doc.base_url
					}
				},
				freeze: true,
				freeze_message: __('Testing connection...'),
				callback(r) {
					const res = r.message || {};
					if (res.ok) {
						frappe.msgprint({
							title: __('Connection Successful'),
							indicator: 'green',
							message: __('Provider: {0}<br>Model: {1}<br>Response time: {2} ms', [res.provider || '', res.model || '', res.ms || 0])
						});
					} else {
						frappe.msgprint({
							title: __('Connection Failed'),
							indicator: 'red',
							message: __(res.message || 'Could not connect.')
						});
					}
				}
			});
		});

		frm.add_custom_button(__('Test Embedding'), () => {
			const savedKey = (v) => (v && !String(v).includes('*')) ? String(v) : '';
			frappe.call({
				method: 'frontend_custom_app.api.doubts.test_embedding_connection',
				args: {
					doc: {
						provider: frm.doc.provider,
						api_key: savedKey(frm.doc.api_key),
						base_url: frm.doc.base_url,
						embedding_provider: frm.doc.embedding_provider,
						embedding_model: frm.doc.embedding_model,
						embedding_api_key: savedKey(frm.doc.embedding_api_key),
						embedding_base_url: frm.doc.embedding_base_url
					}
				},
				freeze: true,
				freeze_message: __('Testing embedding...'),
				callback(r) {
					const res = r.message || {};
					if (res.ok) {
						frappe.msgprint({
							title: __('Embedding Works'),
							indicator: 'green',
							message: __('Provider: {0}<br>Model: {1}<br>Dimensions: {2}<br>Response time: {3} ms', [res.provider || '', res.model || '', res.dimensions || 0, res.ms || 0])
						});
					} else {
						frappe.msgprint({
							title: __('Embedding Test Failed'),
							indicator: 'red',
							message: __(res.message || 'Could not test embeddings.')
						});
					}
				}
			});
		});

		frm.add_custom_button(__('Fetch Models'), () => {
			frappe.call({
				method: 'frontend_custom_app.api.doubts.fetch_models',
				args: {
					doc: {
						provider: frm.doc.provider,
						model: frm.doc.model,
						api_key: (frm.doc.api_key && !String(frm.doc.api_key).includes('*')) ? frm.doc.api_key : '',
						base_url: frm.doc.base_url
					}
				},
				freeze: true,
				freeze_message: __('Fetching models...'),
				callback(r) {
					const res = r.message || {};
					if (!res.ok) {
						frappe.msgprint({
							title: __('Fetch Models Failed'),
							indicator: 'red',
							message: __(res.message || 'Could not fetch models.')
						});
						return;
					}
					const models = res.models || [];
					if (!models.length) {
						frappe.msgprint({
							title: __('No Models Found'),
							indicator: 'orange',
							message: __('The provider returned no models. You can still type the model name manually.')
						});
						return;
					}

					const d = new frappe.ui.Dialog({
						title: __('Select a Model ({0})', [models.length]),
						fields: [
							{
								fieldname: 'model',
								fieldtype: 'Select',
								label: __('Model'),
								options: [''].concat(models).join('\n'),
								reqd: 1,
								default: frm.doc.model || ''
							},
							{
								fieldname: 'hint',
								fieldtype: 'HTML',
								options: `<p class="text-muted small" style="margin-top:8px">${__('Tip: use Test Connection after selecting. Verified Groq models on this key: qwen/qwen3.8-27b or allam-2-7b.')}</p>`
							}
						],
						primary_action_label: __('Use This Model'),
						primary_action(values) {
							frm.set_value('model', values.model);
							d.hide();
							frappe.show_alert({ message: __('Model set to {0}. Click Save to keep it.', [values.model]), indicator: 'green' });
						}
					});
					d.show();
				}
			});
		});
	}
});
