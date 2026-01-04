from odoo import models, fields, api, _
from odoo.exceptions import UserError

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    def action_master_mass_approve(self):
        """ 
        Dipanggil oleh Server Action.
        Memproses PO: Request -> Force Approve -> Confirm 
        """
        for order in self:
            # Hanya proses yang statusnya Draft/Sent
            if order.state not in ['draft', 'sent']:
                continue

            # 1. Trigger Request Approval (jika belum ada line)
            if not order.approval_line_ids:
                # Kita try-except agar jika ada error di satu record, 
                # proses massal tidak berhenti total (opsional), 
                # tapi untuk migrasi sebaiknya biarkan error muncul agar ketahuan.
                order.action_request_approval()

            # 2. FORCE APPROVE semua lines
            # Bypass logika user group, langsung tembak status di DB
            if order.approval_line_ids:
                order.approval_line_ids.write({
                    'status': 'approved',
                    'approver_user_id': self.env.user.id,
                    'approval_date': fields.Datetime.now(),
                    # Gunakan tanda tangan admin jika ada
                    'approver_signature': self.env.user.signature_image or False 
                })
            
            # Refresh cache compute fields (is_fully_approved)
            order.invalidate_recordset()

            # 3. Confirm Order
            # Karena is_fully_approved sudah True, button_confirm akan lolos validasi
            order.button_confirm()

class AccountMove(models.Model):
    _inherit = 'account.move'

    def action_master_mass_approve(self):
        """ 
        Dipanggil oleh Server Action.
        Memproses Bill: Request -> Force Approve -> Post 
        """
        for move in self:
            # Hanya proses Vendor Bill yang Draft
            if move.state != 'draft' or move.move_type != 'in_invoice':
                continue

            # 1. Trigger Request Approval
            if not move.approval_line_ids:
                move.action_request_approval()

            # 2. FORCE APPROVE semua lines
            if move.approval_line_ids:
                move.approval_line_ids.write({
                    'status': 'approved',
                    'approver_user_id': self.env.user.id,
                    'approval_date': fields.Datetime.now(),
                    'approver_signature': self.env.user.signature_image or False
                })

            move.invalidate_recordset()

            # 3. Post (Confirm) Bill
            move.action_post()